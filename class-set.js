/* 히즈클래스 학생 앱 · 학습 세트 화면(SP1 · 12-29) — 처음 세트를 열 때 한 번 읽음(class.html lsGet) · window.LecSet
   맡은 것 = 그리기와 «다음 할 일»만: 어휘 · 구문 첫 화면(막대 셋 · 목록 · 뜻 가림 · 영어 가림) · 외우기 → 고르기 → 쓰기 · 시험 · 답 시간 · 화면 속 영어 자판 · 결과
   셈 · 저장 · 소리 · 시험 주고받기는 모두 class.html 과 class-api.js 의 것을 고리(H)로 부름 · 이 파일을 못 읽으면 class.html 의 지금 화면이 그대로 나옴
   누름 이름은 모두 s1Z… · 시험의 고르기 · 확인 · 다음은 지금 이름(s1opt · s1chk · s1next) 그대로
   고르기 · 쓰기 연습은 서버에 보내지 않음 · 시험의 맞음 · 틀림 · 통과는 서버 답 그대로 */
(function (w) {
  'use strict';
  var H = null, L = null, STEP = 10, TM = 0, KEYP = [], HOLD = 0, DN = 0;
  var K_TM = 'lec-set-tm', K_WD = 'lec-set-wd', K_KY = 'lec-set-ky', MEMO = {};
  var KIND = { voc: '어휘', gu: '구문', gram: '문법' };

  function $(id) { return document.getElementById(id); }
  function app() { return document.getElementById('app') || document.body; }
  function has(o, k) { return !!o && Object.prototype.hasOwnProperty.call(o, k); }
  function attr(el, k) { return (el && el.getAttribute && el.getAttribute(k)) || ''; }
  function W() { return H.W(); }
  function esc(s) { return H.esc(s); }
  /* 이 기기에 적어 두는 것(답 시간 · 외운 틀린 어휘 · 자판 종류) · 학생 열쇠 지문이 다르면 안 읽음 · 미리 보기 = 메모리만 */
  function load(k) {
    var o = null, f = H.fp(H.S.key);
    if (H.pv()) return (has(MEMO, k) && MEMO[k]) || {};
    try { o = JSON.parse(w.localStorage.getItem(k) || 'null'); } catch (e) { o = null; }
    if (!o || typeof o !== 'object' || o.f !== f) o = (has(MEMO, k) && MEMO[k] && MEMO[k].f === f) ? MEMO[k] : { f: f };
    MEMO[k] = o;
    return o;
  }
  function save(k, o) {
    o.f = H.fp(H.S.key); MEMO[k] = o;
    if (H.pv()) return;
    try { w.localStorage.setItem(k, JSON.stringify(o)); } catch (e) { /* 없음 */ }
  }

  /* ------------------------------------------------------------ 생김새 · @ = 이 틀 안(.lx) */
  var CSS = [
    ':root{--zt:#EAE4D6;--zts:inset 0 1px 2px rgba(74,58,24,.26),0 1px 0 rgba(255,255,255,.9);--zf:linear-gradient(180deg,#F0DDB2,#D2B074 34%,#D2B074 52%,#B08A48);--zfs:inset 0 .6px 0 rgba(255,255,255,.55),inset 0 -.6px 0 #9C773A,0 1px 1.5px rgba(74,58,24,.30);',
    '--z1:#1A1A18;--z2:#57534A;--zl:#F0EAD9;--zic:#85754B;--zsg:#EFE8D5;--zsgs:inset 0 1px 2px rgba(108,85,38,.20),inset 0 0 0 .5px rgba(108,85,38,.10);--zon:linear-gradient(180deg,#FFFEFA,#F9F4E6);--zons:0 0 0 .75px #D9CDA9,0 1px 3px rgba(90,70,30,.24);',
    '--zcv:linear-gradient(180deg,#EDE5CF,#F4EEDD);--zcvs:inset 0 1px 1.5px rgba(108,85,38,.24),inset 0 0 0 .5px rgba(108,85,38,.12);--zk:linear-gradient(180deg,#FFFEFB,#FBF7EC);--zkb:#E4DAC0;--zks:inset 0 1px 0 #FFF,0 1px 0 rgba(188,170,126,.75),0 4px 8px -3px rgba(88,72,36,.30);--zkd:linear-gradient(180deg,#F1E7CC,#F6EFDB);--zkdb:#D2C094;--zln:#CDBF9C;--zbg:#F6F1E1}',
    'html.dk{--zt:#0A0D0C;--zts:inset 0 1px 2px rgba(0,0,0,.6),inset 0 0 0 1px rgba(242,236,223,.13);--zfs:none;--z1:#F2EFE6;--z2:#B9B3A5;--zl:#323834;--zic:#C9B481;--zsg:#0A0D0C;--zsgs:inset 0 0 0 1px rgba(242,236,223,.13);--zon:linear-gradient(180deg,#2A2F2C,#202523);--zons:0 0 0 .75px rgba(231,211,160,.5);',
    '--zcv:#2A302C;--zcvs:inset 0 0 0 1px rgba(242,236,223,.12);--zk:linear-gradient(180deg,#2A2F2C,#202523);--zkb:rgba(242,236,223,.12);--zks:0 1px 0 rgba(0,0,0,.6);--zkd:#39403B;--zkdb:rgba(231,211,160,.5);--zln:#6B6A60;--zbg:#121613}',
    /* 틀: 위에서 아래로 한 줄 · 큰 단추는 늘 화면 아래 */
    '.wrap.lx{padding-bottom:0}.lx .sw{display:flex;flex-direction:column;box-sizing:border-box;min-height:100vh;padding-bottom:calc(16px + env(safe-area-inset-bottom))}@supports (height:100svh){.lx .sw{min-height:100svh}}',
    '.lx .zsp{flex:1 1 auto;min-height:12px}.lx .zft{flex:none;margin-top:12px}.lx .zft.st{position:sticky;bottom:0;z-index:3;margin:0 -20px calc(-16px - env(safe-area-inset-bottom));padding:14px 20px calc(16px + env(safe-area-inset-bottom));background:linear-gradient(180deg,rgba(0,0,0,0),var(--zbg) 16px);-webkit-mask-image:none}',
    '@ .zft .btn-fill{margin:0}:root:root:root:root:root:root .lx .shd.t .sht{color:var(--z1)}',
    /* 막대 */
    '.zbar{display:block;position:relative;height:7px;border-radius:3.5px;background:var(--zt);box-shadow:var(--zts)}.zbar u{display:block;height:7px;min-width:0;border-radius:3.5px;background:var(--zf);box-shadow:var(--zfs);text-decoration:none}.zbar u[data-e="0"]{display:none}.zbar b{position:absolute;top:-3px;width:1.5px;height:13px;margin-left:-.75px;background:var(--z1)}',
    '.zst{display:grid;grid-auto-flow:column;grid-auto-columns:minmax(0,1fr);gap:16px;margin:0}.zst button{display:block;min-width:0;min-height:52px;margin:0;padding:12px 0 6px;border:0;background:none;color:var(--z2);font-size:14px;line-height:20px;text-align:left}.zst .t{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:0 4px;margin-top:9px}.zst .t span{white-space:nowrap}.zst .v{color:var(--z1);font-weight:600}.zst svg{display:block}.zst .v{display:inline-flex;align-items:center;gap:3px}@media (max-width:389px){.zst.n3{gap:12px}.zst.n3 button{font-size:13px}}@media (max-width:349px){.zst.n3{gap:10px}.zst.n3 button{font-size:12px}.zst.n3 .t{column-gap:2px}}',
    '@ .cdx .smt.z2{margin-top:-4px}.lx .cdx .rows.sst{padding:0;background:none;box-shadow:none;border:0}',
    '.zb3{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:7px;margin:0 0 16px}.zb3 .zbar{height:6px}.zb3 .zbar u{height:6px}',
    /* 목록 판 */
    '.zw{margin:16px 0 0;padding:6px 0 9px;border-radius:28px;background:var(--u-cd);box-shadow:var(--u-cs)}.zhh{display:flex;align-items:center;gap:8px;min-height:44px;padding:0 8px 0 20px}.zhh h2{flex:1 1 auto;min-width:0;margin:0;font-size:17px;line-height:24px;font-weight:600;letter-spacing:-.02em;color:var(--z1)}.zhh button{display:flex;align-items:center;gap:6px;min-height:44px;padding:0 12px;border:0;background:none;color:var(--z2);font-size:15px;font-weight:400}.zhh svg{flex:none}',
    '.zsg{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));margin:0 14px 4px;padding:0 3px;border-radius:21px;background:linear-gradient(var(--zsg),var(--zsg)) 0 50%/100% 42px no-repeat}.zsg button{position:relative;min-height:44px;padding:0;border:0;background:none;color:var(--z2);font-size:14.5px;font-weight:400}.zsg button span{display:flex;align-items:center;justify-content:center;height:36px;border-radius:18px}.zsg button[aria-pressed="true"]{color:var(--z1);font-weight:600}.zsg button[aria-pressed="true"] span{background:var(--zon);box-shadow:var(--zons)}',
    '.zr{list-style:none;margin:0;padding:0 20px}.zr li{display:flex;align-items:center;min-height:48px;border-top:1px solid var(--zl)}.zr li:first-child{border-top:0}.zr .e,.zr .m{box-sizing:border-box;min-width:0;padding:7px 10px 7px 0;overflow-wrap:break-word}.zr .e{flex:0 0 46%;color:var(--z1);font-size:17px;line-height:23px;font-weight:600;letter-spacing:-.01em}.zr .m{flex:1 1 0;color:var(--z1);font-size:16px;line-height:22px;word-break:keep-all}',
    '.zr .m small{display:block;margin-top:1px;color:var(--z2);font-size:14px;line-height:20px}.zr .s{display:flex;flex:none;align-items:center;justify-content:center;width:44px;height:44px;margin:0 -12px 0 0;padding:0;border:0;background:none;color:var(--zic)}.zr .s[hidden]{display:block;visibility:hidden}',
    '.zr button.e,.zr button.m{min-height:44px;margin:0;border:0;background:none;text-align:left}.zr .c{display:block;width:118px;max-width:100%;height:27px;border-radius:9px;background:var(--zcv);box-shadow:var(--zcvs)}',
    '.zr li.lg{display:grid;grid-template-columns:minmax(0,1fr) auto;padding:6px 0}.zr li.lg .e,.zr li.lg .m{grid-column:1;padding:4px 10px 4px 0}.zr li.lg .e{grid-row:1}.zr li.lg .m{grid-row:2}.zr li.lg .s{grid-column:2;grid-row:1/3}',
    '.zc .zm,.zrs h1,@ .vcard .vb .vm,.zex>span,.zex small,.zr .e,.zr .m{text-wrap:balance}.zex>span{display:block}',
    '.zr.gu li{padding:8px 0}.zr.gu .b{display:flex;flex:1 1 0;flex-direction:column;min-width:0}.zr.gu .e,.zr.gu .m{flex:none;padding:3px 10px 3px 0}.zr.gu .e{font-size:16px;line-height:23px}.zr.gu .m{font-size:15px;line-height:22px;color:var(--z2)}.zr.gu .c{width:88%}',
    '.zq1{margin:16px 0 0;color:var(--z2);font-size:15px;line-height:22px;text-align:center}.zq1.k{color:var(--z1);font-size:17px;line-height:24px;font-weight:600}.lx .ztx{display:flex;align-items:center;justify-content:center;min-height:44px;margin:12px auto 0;padding:0 16px;border:0;background:none;color:var(--z2);font-size:15.5px;font-weight:600}.lx .err:empty{display:none}',
    '.zsk{display:block;height:12px;margin:18px 0;border-radius:6px;background:var(--zl)}',
    /* 카드 */
    '@ .vcard{flex:1 1 auto;height:auto;min-height:280px}@media (min-width:768px){@ .vcard,@ .zc{max-height:720px}.lx.zq .sw{min-height:min(860px,100vh)}}.lx .vsw{touch-action:pan-y}.lx .vbtns{flex:none;margin-top:14px}',
    '@ .vcard .vno{display:none}@ .vcard .vf{gap:12px;padding:52px 20px}@ .vcard .vf .vw{font-size:48px;line-height:56px;font-weight:600;overflow-wrap:normal}@ .vcard .vf.z40 .vw{font-size:40px;line-height:48px}@ .vcard .vf.z34 .vw{font-size:34px;line-height:41px}@ .vcard .vf.zo .vw{font-size:26px;line-height:33px;overflow-wrap:anywhere}@ .vcard .vf.zo.s22 .vw{font-size:22px;line-height:29px}',
    '@ .vcard .vb{gap:4px;padding:56px 24px 34px}@ .vcard .vb .ve{color:var(--z2);font-size:19px;line-height:26px;font-weight:400}@ .vcard .vb .vm{margin:0;color:var(--z1);font-size:38px;line-height:48px;font-weight:600;overflow-wrap:normal;word-break:keep-all}@ .vcard .vb.z28 .vm{font-size:30px;line-height:39px}@ .vcard .vb.z22 .vm,@ .vcard .vb.zo .vm{font-size:22px;line-height:31px}@ .vcard .vb.zo .vm{overflow-wrap:anywhere}',
    '.zex{display:block;box-sizing:border-box;width:100%;max-width:290px;margin:22px 0 0;padding:20px 0 0;border-top:1px solid var(--zln);color:var(--z1);font-size:18px;line-height:28px;font-weight:400}.zex b{font-weight:600}.zex small{display:block;margin-top:6px;color:var(--z2);font-size:15px;line-height:22px}.vb.z28 .zex{margin-top:16px;padding-top:14px}.vb.z22 .zex,.vb.zo .zex{margin-top:12px;padding-top:10px;font-size:16px;line-height:23px}',
    /* 고르기 · 쓰기 카드 */
    '@ .zc{position:relative;display:flex;flex:1 1 auto;flex-direction:column;box-sizing:border-box;min-height:200px;margin:0;padding:18px 20px 22px;color:var(--z1);text-align:center}.zc .zt,.zc .zb{display:flex;flex:1 1 0px;flex-direction:column}.zc .zb{justify-content:flex-end}.zc .zb .sx{margin:16px 0 0;text-align:center}.zc .zt p{margin:0 0 4px;color:var(--z2);font-size:14px;line-height:20px;font-weight:400}.zc .zt p.k{color:var(--z1);font-weight:600}.zc .snote{margin:14px 0 0;color:var(--z2);font-size:13.5px;line-height:20px;text-align:center}',
    '.zc .sqw{margin:0;padding:0;color:var(--z1);font-size:40px;line-height:48px;font-weight:600;letter-spacing:-.01em;overflow-wrap:normal}.zc.f1 .sqw{font-size:32px;line-height:40px}.zc.f2 .sqw{font-size:26px;line-height:33px;overflow-wrap:anywhere}.zc.f3 .sqw{font-size:22px;line-height:29px;overflow-wrap:anywhere}',
    '.zc .sqg{margin:0;font-size:22px;line-height:1.7;text-align:center;overflow-wrap:break-word}.zc.f1 .sqg{font-size:20px;line-height:1.6}.zc.f2 .sqg{font-size:18px;line-height:1.55}.zc.f3 .sqg{font-size:16px;line-height:1.5}',
    '.zc .zs{margin:0 0 10px;color:var(--z2);font-size:15px;line-height:22px}.zc .zm{margin:0;color:var(--z1);font-size:34px;line-height:43px;font-weight:600;word-break:keep-all;overflow-wrap:break-word}.zc.f1 .zm{font-size:27px;line-height:35px}.zc.f2 .zm{font-size:22px;line-height:29px}.zc.f3 .zm{font-size:18px;line-height:25px}',
    '@ .zx{display:block;box-sizing:border-box;width:auto;min-width:210px;max-width:100%;min-height:47px;margin:34px auto 0;padding:0 12px 10px;border:0;border-bottom:1px solid var(--zln);border-radius:0;background:none;box-shadow:none;color:var(--z1);font-size:30px;line-height:36px;font-weight:600;letter-spacing:.02em;text-align:center;overflow-wrap:anywhere}@ input.zx{width:300px;height:48px;outline:0}@ input.zx:focus{border-bottom:2px solid var(--z1);padding-bottom:9px}@ .zx.l1{font-size:23px;line-height:30px;letter-spacing:0}@ .zx.l2{font-size:18px;line-height:25px;letter-spacing:0}@ .zx.no{border-bottom-color:#B4233F}.zc.f2 .zx,.zc.f3 .zx{margin-top:16px}',
    '.zx i{display:inline-block;width:2px;height:1em;margin:0 0 -.14em 3px;background:var(--z1);animation:zcr 1.06s steps(1) infinite}.zx.h i{display:none}@keyframes zcr{50%{opacity:0}}@media (prefers-reduced-motion:reduce){.zx i{animation:none}}',
    '@ .zc .sfb{min-height:24px;margin:14px 0 0;font-size:16px;line-height:23px;text-align:center}@ .zfb,@ .sopts+.sfb{min-height:24px;margin:10px 0 0;text-align:center}.lx .sopts{flex:none;margin:4px 0 0}@ .sopts .sopt{margin-top:10px;font-size:17px}@ .sopts .sopt[disabled]{opacity:1}',
    '.ztm{position:absolute;left:24px;right:24px;bottom:12px;display:block;height:4px;border-radius:2px;overflow:hidden}.ztm i{display:block;width:100%;height:4px;border-radius:2px;background:var(--z1);transform-origin:0 50%}@ .zc.tm{padding-bottom:30px}',
    '@ .zc.lk{flex:0 0 auto;overflow-x:hidden;overflow-y:auto;-webkit-overflow-scrolling:touch}',
    /* 바른 답 = 검정 굵게 + 가는 샴페인 골드 밑줄(문제 풀 때 · 결과 모두) · 틀린 글자는 지금 색 그대로 */
    ':root:root:root:root:root:root .lx .sdf .sdr,:root:root:root:root:root:root .lx .sfa .sdr,:root:root:root:root:root:root .lx .sfix,:root:root:root:root:root:root .lx .sslot.sslot.ok{background:none;color:var(--z1);font-weight:600;text-decoration:underline;text-decoration-color:#B08A48;text-decoration-thickness:1.5px;text-underline-offset:4px}:root:root:root:root:root:root .lx .sslot.sslot.ok{border-color:transparent;box-shadow:none}:root:root:root:root:root:root .lx .sfix{padding:0 1px}',
    '.zlt{display:block;margin:0 0 2px;color:var(--z1)}',
    /* 자판 */
    '.zpad{flex:none;max-width:560px;width:calc(100% + 24px);margin:10px -12px 0;-webkit-user-select:none;user-select:none;touch-action:manipulation}.zpad>div{display:flex;justify-content:center;gap:6px;margin-top:9px}.zpad button{box-sizing:border-box;height:50px;margin:0;padding:0;border:1px solid var(--zkb);border-radius:10px;background:var(--zk);box-shadow:var(--zks);color:var(--z1);font-size:22px;line-height:1;font-weight:400;touch-action:manipulation;-webkit-tap-highlight-color:transparent}',
    '.zpad .l{flex:0 0 calc((100% - 54px)/10)}.zpad .o{display:flex;flex:1 1 0;align-items:center;justify-content:center;color:var(--z2)}.zpad button.dn{background:var(--zkd);border-color:var(--zkdb);box-shadow:none}.zpad .g{gap:8px;padding:0 4px}.zpad .g button{height:52px;border-radius:14px;font-size:16px;color:var(--z2)}.zpad .g .sp{flex:176 1 0}.zpad .g .hy{flex:0 0 52px;font-size:22px;color:var(--z1)}.zpad .g.k3{gap:6px}.zpad .g .kb{flex:0 0 62px;font-size:14px}.zpad .g.k3 .sp{font-size:15px;white-space:nowrap}.zpad .g.k3 .hy{flex-basis:42px}@ .zpad .g.k3 .btn-fill{flex-grow:240}@ .zpad .g .btn-fill{flex:184 1 0;width:auto;height:52px;min-height:52px;margin:0;border-radius:14px;color:#FFFDF6;font-size:17px;font-weight:600}@media (min-width:600px){.zpad{margin-left:auto;margin-right:auto}}',
    '.lx.wr .zc{min-height:170px}@media (max-height:640px){.zpad>div{margin-top:7px}.zpad button{height:44px}.zpad .g button,@ .zpad .g .btn-fill{height:46px;min-height:46px}.lx.wr .zc{min-height:150px}:root:root:root .lx.wr .zc{padding-top:10px}@ .zx{margin-top:16px}}',
    /* 결과 */
    '.zrs{margin:0;padding:26px 20px 22px;border-radius:28px;background:var(--u-cd);box-shadow:var(--u-cs);text-align:center}.zrs h1{margin:0;color:var(--z1);font-size:27px;line-height:36px;font-weight:600;letter-spacing:-.02em;word-break:keep-all}.zrs p{margin:6px 0 0;color:var(--z2);font-size:15px;line-height:22px}.zrs .zbar{margin:20px 0 4px}.zrs .k3f{width:128px;height:95px;margin:-4px auto 8px}@media (prefers-reduced-motion:no-preference){.zrs .k3f{animation:k3i .4s .1s ease-out both}}.lx .rw{margin-top:16px}'
  ].join('\n').replace(/@ /g, ':root:root:root .lx ');
  function css() {
    var e;
    if ($('zCss')) return;
    e = document.createElement('style');
    e.id = 'zCss'; e.textContent = CSS;
    document.head.appendChild(e);
  }

  var SV = {
    ok: '<svg width="13" height="13" viewBox="0 0 13 13" fill="none" aria-hidden="true" focusable="false"><path d="M2.2 6.8l2.8 2.8 5.8-6" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    cv: '<svg width="8" height="14" viewBox="0 0 8 14" fill="none" aria-hidden="true" focusable="false"><path d="M1 1l6 6-6 6" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    say: '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M4 9.5v5h3.4L12 18.5v-13L7.4 9.5z"/><path d="M15.6 9.2a4 4 0 0 1 0 5.6M18.2 6.8a7.4 7.4 0 0 1 0 10.4"/></svg>',
    del: '<svg width="24" height="18" viewBox="0 0 24 18" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M8 1.5h13a1.5 1.5 0 0 1 1.5 1.5v12a1.5 1.5 0 0 1-1.5 1.5H8L1.5 9z"/><path d="M12 6l6 6M18 6l-6 6"/></svg>'
  };

  /* 머리: 왼쪽 단추 · 가운데 이름 · 오른쪽 셈 · 아래 막대(한 줄 또는 세 토막) */
  function head(back, t, cnt, pct) {
    return '<div class="shd' + (t ? ' t' : '') + '"><button class="backb" type="button" data-act="s1back"><span class="ar" aria-hidden="true">‹</span>' + back + '</button>' +
      (t ? '<h1 class="sht">' + t + '</h1>' : '<span class="sp"></span>') + (cnt ? '<span class="sc">' + cnt + '</span>' : '') + '</div>' +
      (typeof pct === 'number' ? '<div class="sbar" aria-hidden="true"><b style="width:' + Math.max(0, Math.min(100, pct)) + '%"></b></div>' : '');
  }
  function bar(pct, line) {
    pct = Math.max(0, Math.min(100, Math.round(pct) || 0));
    return '<span class="zbar" aria-hidden="true"><u data-e="' + (pct ? 1 : 0) + '" style="width:' + pct + '%"></u>' + (line ? '<b style="left:' + line + '%"></b>' : '') + '</span>';
  }
  function bar3(st, f) {
    var i, h = '<div class="zb3" aria-hidden="true">';
    for (i = 0; i < 3; i += 1) h += bar(i < st ? 100 : (i === st ? f * 100 : 0));
    return h + '</div>';
  }
  function page(h, x) { css(); H.page(h, 'lx' + (x ? ' ' + x : '')); }

  /* ------------------------------------------------------------ 세트를 엶 */
  function open(s) {
    var x = W();
    css();
    if (!s) { H.start(); return; }
    if (s.kind === 'gram') {
      if (+s.ans_t > 0 && !(s.me && s.me.test === 'pass')) gramHome(); else H.start();   /* 답 시간이 있는 문법 세트만 시작 화면 한 장(열자마자 시간이 가지 않게) · 이미 통과 = 지금 통과 화면 */
      return;
    }
    x.hz = { cov: 'a', all: false, op: {} };
    home('');
  }
  function pcOf(s) { return L.setPc(s && s.pass_pc); }
  function timeTx(s) {
    var a = L.setSec(s.ans_t, 'c'), b = L.setSec(s.ans_t, 'w');
    return a ? '고르기 ' + a + '초 · 쓰기 ' + b + '초 안에 답해요' : '';
  }
  function gramHome() {
    var x = W(), s = x.s, m = s.me || {}, n = +s.test_n || +s.n || 0, lk = m.next === 'tomorrow' && m.test !== 'open';
    x.mode = 'zhome';
    page(head('목록') + H.cdx('gram', s.title, n + '문제 · ' + pcOf(s) + '점부터 통과</p><p class="smt z2">' + timeTx(s), '') +
      '<div class="zsp"></div><div class="zft">' + (lk ? '<p class="zq1">내일 다시 볼 수 있어요.</p>' : '<button class="btn-fill" type="button" data-act="s1test">' + (m.test === 'open' ? '이어서 풀기' : '시작') + '</button>') + '</div>');
  }

  /* ------------------------------------------------------------ 첫 화면(어휘 · 구문) */
  function home(err) {
    var x = W();
    if (x.kind === 'gram') { gramHome(); return; }
    H.hush();
    x.mode = 'zhome'; x.fl = null; x.t = null; x.q = null; x.g = null; x.gz = 0; x.busy = false;
    x.s = H.find(x.id) || x.s;
    if (!x.hz) x.hz = { cov: 'a', all: false, op: {} };
    paint(err || '');
    try { w.scrollTo(0, 0); } catch (e) { /* 없음 */ }
    if (!x.items && !openTry(x)) items(x);
    if ((H.S.setDirty || err) && !x.sv && !x.pend) fresh();   /* 못 연 채 돌아온 때도(다른 기기에서 바뀌었을 수 있음) */
  }
  function again() {
    var x = W(), y = w.pageYOffset || 0, e = $('sErr');
    if (!x || x.mode !== 'zhome') return;
    if (DN && Date.now() - DN < 1500) { setTimeout(again, 90); return; }   /* 손가락이 닿아 있는 동안 다시 그리면 그 누름이 사라짐 */
    paint(e ? e.textContent : '');
    try { w.scrollTo(0, y); } catch (e1) { /* 없음 */ }
  }
  /* 목록 묶음을 새로 받아 막대를 새 값으로(저장이 끝난 뒤에) */
  function fresh() {
    var x = W();
    H.fresh(function () {
      if (W() !== x) return;
      x.s = H.find(x.id) || x.s;
      if (x.mode === 'zhome') { if (!x.items && !x.hl && !openTry(x)) items(x); again(); }
    });
  }
  function openTry(x) { return x.kind === 'voc' && !!(x.s.me && x.s.me.test === 'open'); }
  function put(x, r) {
    var a = r.items || [], i;
    x.items = a; x.cards = r.cards || {}; x.byK = {};
    for (i = 0; i < a.length; i += 1) { if (a[i] && a[i].k) x.byK[a[i].k] = a[i]; }
    if (x.kind === 'voc') keyKind(x);
  }
  function items(x, then) {
    var my = H.my();
    x.hl = 1;
    L.setItems(H.S.key, x.id).then(function (r) {
      if (my !== H.my() || W() !== x) return;
      x.hl = 0;
      if (r && r.ok) { put(x, r); if (then) then(); else again(); return; }
      if (then) { then(); return; }
      if (x.mode !== 'zhome') return;
      if (r && r.err === 'testing') { x.s.me = x.s.me || {}; x.s.me.test = 'open'; again(); return; }
      if (H.gone(r)) return;
      x.hx = H.tx(r && r.err, 'open'); again();
    }, function () {
      if (my !== H.my() || W() !== x) return;
      x.hl = 0;
      if (then) { then(); return; }
      x.hx = H.net(); again();
    });
  }
  function card(x, k) { return (x.cards && x.cards[k]) || {}; }
  function wrongs(x) {
    var o = [], i;
    if (x.kind !== 'voc' || !x.items) return o;
    for (i = 0; i < x.items.length; i += 1) { if (L.setInDue(card(x, x.items[i].k))) o.push(x.items[i]); }
    return o;
  }
  function sigOf(a) { var o = [], i; for (i = 0; i < a.length; i += 1) o.push(a[i].k); return a.length + ':' + H.fp(o.sort().join(',')); }
  /* 아직 안 본 첫 묶음(열 개) */
  function chunk(x) {
    var n = x.items.length, i, c;
    for (i = 0; i < n; i += 1) { if (+card(x, x.items[i].k).s !== 1) { c = Math.floor(i / STEP) * STEP; return { a: c, b: Math.min(n, c + STEP) }; } }
    return null;
  }
  function seenOf(x) {
    var n = 0, i, m = x.s.me || {};
    if (!x.items) return Math.min(+x.s.n || 0, +m.seen || 0);
    for (i = 0; i < x.items.length; i += 1) { if (+card(x, x.items[i].k).s === 1) n += 1; }
    return n;
  }
  function rangeTx(a, b) { return a + 1 === b ? String(b) : (a + 1) + '–' + b; }

  /* 큰 단추 하나 = 다음 할 일 · {t 글, a 누름, w 틀린 것} · 없으면 {q 글} */
  function next(x) {
    var s = x.s, m = s.me || {}, n = +s.n || 0, t = m.test || 'none', wr, c, q, rx = H.rx(s), seen;
    if (x.kind === 'gu') return nextGu(x, rx);
    if (t === 'open') return { t: '이어서 시험 보기', a: 'test', off: !!x.pend };   /* 보낸 답이 아직 안 돌아옴 = 잠깐 못 누름 */
    if (t === 'pass') {
      if (rx && rx.a) return { t: '다시 말할 어휘 ' + rx.a + '개', a: 'rx' };
      if (rx && rx.d < rx.n) return { t: '말하기', a: 'rx' };
      q = H.S.set && H.S.set.due && +H.S.set.due.n > 0 ? H.S.set.due : null;
      if (q && +q.now > 0) return { t: '쌓인 오답 ' + (+q.n) + '개', a: 'due' };
      return { t: '목록으로', a: 'back', q: '다 했어요' + (q ? ' · 쌓인 오답 ' + (+q.n) + '개는 내일부터' : '') };
    }
    if (t === 'fail' && x.items) {
      wr = wrongs(x);
      c = wr.length && load(K_WD)[x.id] !== sigOf(wr);
      if (m.left === 0) return c ? { t: '틀린 ' + wr.length + '개 외우기', a: 'Zfl', w: 1, q: '시험은 내일 다시 볼 수 있어요' } : { t: '목록으로', a: 'back', q: '시험은 내일 다시 볼 수 있어요' };   /* 하루 시험 횟수를 다 씀 */
      if (c) return { t: '틀린 ' + wr.length + '개 외우고 시험 보기', a: 'Zfl', w: 1, tq: 1 };
      return { t: '다시 시험 보기', a: 'test' };
    }
    if (t === 'fail') return { t: '다시 시험 보기', a: 'test' };
    if (x.items) { c = chunk(x); if (c) return { t: rangeTx(c.a, c.b) + ' 외우기', a: 'Zfl', tq: 1 }; }
    else {
      seen = seenOf(x);
      if (seen < n) { c = Math.floor(seen / STEP) * STEP; return { t: rangeTx(c, Math.min(n, c + STEP)) + ' 외우기', a: 'Zfl', tq: 1 }; }
    }
    return { t: '시험 보기', a: 'test' };
  }
  function recsOf(s) {
    var a = (s.me && s.me.recs) || [], o = { n: +s.pick || a.length, d: 0, a: 0 }, i, st;
    for (i = 0; i < a.length; i += 1) { st = a[i] && a[i].st; if (st === 'again') o.a += 1; else if (st) o.d += 1; }
    return o;
  }
  function nextGu(x, rx) {
    var s = x.s, m = s.me || {}, n = +s.n || 0, said = Math.min(n, +m.said || 0), r;
    if (rx) {
      if (rx.a) return { t: '다시 말할 구문 ' + rx.a + '개', a: 'Zgu', z: 0 };
      if (rx.d < rx.n) return { t: rx.d ? '이어서 말하기' : '말하기', a: 'Zgu', z: 0 };
      return { t: '목록으로', a: 'back', q: '다 했어요' };
    }
    r = recsOf(s);
    if (r.a) return { t: '다시 녹음할 문장 ' + r.a + '개', a: 'Zgu', z: 2 };
    if (said < n) return { t: said ? '이어서 따라 말하기' : '따라 말하기', a: 'Zgu', z: 1 };
    if (r.n && r.d < r.n) return { t: '녹음', a: 'Zgu', z: 2 };
    return { t: '목록으로', a: 'back', q: '다 했어요' };
  }

  function stat(act, name, pct, val, line, lab) {
    return '<button type="button" data-act="s1' + act + '" aria-label="' + esc(name + ' ' + lab) + '">' + bar(pct, line) + '<span class="t"><span>' + name + '</span><span class="v">' + val + '</span></span></button>';
  }
  function stats(x) {
    var s = x.s, m = s.me || {}, n = +s.n || 0, seen = seenOf(x), rx = H.rx(s), h = '', t = m.test || 'none', best = +m.best || 0, r, said, pc = pcOf(s), tried = t !== 'none' && (best > 0 || t === 'fail' || (t === 'open' && +m.tn > 1));
    if (x.kind === 'gu') {
      said = Math.min(n, +m.said || 0);
      h += stat('Zgu" data-z="1', '따라 말하기', n ? said * 100 / n : 0, n && said >= n ? SV.ok : said + ' / ' + n, 0, n && said >= n ? '다 했어요' : said + ' / ' + n);
      r = rx ? { n: rx.n, d: rx.d, a: rx.a } : recsOf(s);
      if (r.n) h += stat('Zgu" data-z="' + (rx ? 0 : 2), rx ? '말하기' : '녹음', (r.d + r.a) * 100 / r.n, r.d >= r.n ? SV.ok : (r.a ? '다시 ' + r.a : r.d + ' / ' + r.n), 0, r.d >= r.n ? '다 했어요' : (r.a ? '다시 ' + r.a : r.d + ' / ' + r.n));
      return h;
    }
    h += stat('mem', '외우기', n ? seen * 100 / n : 0, n && seen >= n ? SV.ok : seen + ' / ' + n, 0, n && seen >= n ? '다 했어요' : seen + ' / ' + n);
    h += stat('test', '시험', t === 'pass' ? Math.max(best, pc) : best, t === 'pass' ? (best ? best + '점' : '') + SV.ok : (tried ? best + '점' : (t === 'open' ? '보는 중' : '시작 전')), pc,
      (tried ? best + '점 · ' : '') + (t === 'pass' ? '통과' : pc + '점부터 통과'));
    if (rx) h += stat('rx', '말하기', (rx.d + rx.a) * 100 / rx.n, rx.d >= rx.n ? SV.ok : (rx.a ? '다시 ' + rx.a : rx.d + ' / ' + rx.n), 0, rx.d >= rx.n ? '다 했어요' : (rx.a ? '다시 ' + rx.a : rx.d + ' / ' + rx.n));
    return h;
  }

  /* 목록 한 줄 · 가린 칸 = 누르면 그 줄만 보임 */
  function cell(x, it, f) {
    var gu = x.kind === 'gu', t = f === 'e' ? (gu ? L.sayText(String(it.e || '')) : it.w) : (gu ? koText(it.t) : it.m), hid = x.hz.cov === (f === 'e' ? 'e' : 'm') && !x.hz.op[it.k];
    if (x.hz.cov !== (f === 'e' ? 'e' : 'm')) return '<span class="' + f + '"' + (f === 'e' ? ' lang="en"' : '') + '>' + esc(t || '') + '</span>';
    return '<button class="' + f + '" type="button" data-act="s1Zo" data-k="' + esc(it.k) + '"' + (hid ? ' aria-label="' + (f === 'e' ? '영어' : '뜻') + ' 보기"><span class="c"></span>' : (f === 'e' ? ' lang="en"' : '') + '>' + esc(t || '')) + '</button>';
  }
  /* 한 낱말이 영어 칸보다 긴 줄(counterproductiveness …)만 영어 한 줄 → 바로 아래 뜻으로 쌓음 = 낱말 가운데서 끊지 않음 · 가린 줄도 같은 꼴 · 띄어 쓴 표현은 그대로 */
  function stack() {
    var x = W(), u = app().querySelector('.lx .zr:not(.gu)'), e = u && u.querySelector('.e[lang]'), a, c, i, j, t, room, f, on;
    if (!u || !(a = u.children).length) return;
    e = e || u.querySelector('.e'); f = getComputedStyle(e);
    c = document.createElement('canvas').getContext('2d');
    if (!c) return;
    c.font = f.fontWeight + ' ' + f.fontSize + ' ' + f.fontFamily;
    room = u.clientWidth - (parseFloat(getComputedStyle(u).paddingLeft) || 0) * 2;
    room = room * 0.46 - 11;
    for (i = 0; i < a.length; i += 1) {
      t = x.byK && x.byK[attr(a[i], 'data-k')]; e = a[i].querySelector('.e');
      t = String((t ? t.w : (e && e.textContent)) || '').split(/[\s\-\u2013]+/); on = false;
      for (j = 0; j < t.length; j += 1) { if (c.measureText(t[j]).width > room) on = true; }
      if (a[i].classList.contains('lg') !== on) a[i].classList.toggle('lg', on);
    }
  }
  function koText(t) { t = String(t || ''); return /\s\/\s/.test(t) && typeof L.koText === 'function' ? L.koText(t) : t; }
  function sayArg(x, it) { return x.kind === 'gu' ? L.sayText(String(it.e || '')) : it; }
  /* 영어를 가린 줄 = 이름에 영어를 넣지 않음(읽어 주기로 답이 새지 않게) */
  function sayLab(x, it) { return x.kind === 'gu' ? '문장 발음 듣기' : (x.hz.cov === 'e' && !x.hz.op[it.k] ? '' : it.w + ' ') + '발음 듣기'; }
  function row(x, it) {
    var c = cell(x, it, 'e') + cell(x, it, 'm');
    return '<li data-k="' + esc(it.k) + '">' + (x.kind === 'gu' ? '<span class="b">' + c + '</span>' : c) +
      '<button class="s" type="button" data-act="s1Zs" data-k="' + esc(it.k) + '" aria-label="' + esc(sayLab(x, it)) + '"' + (H.sayNo(sayArg(x, it)) ? ' hidden' : '') + '>' + SV.say + '</button></li>';
  }
  function list(x) {
    var a = x.items, wr, c, cur, t, alt = '', h = '', i, gu = x.kind === 'gu', nm = gu ? '구문' : '어휘';
    if (openTry(x)) return '<p class="zq1">시험을 마치면 어휘 목록이 다시 열려요</p>';
    if (!a) {
      if (x.hx) return '<p class="zq1" role="alert">' + esc(x.hx) + '</p><button class="ztx" type="button" data-act="s1Zld">다시 해 보기</button>';
      for (i = 0; i < 6; i += 1) h += '<li aria-hidden="true"><span class="e"><span class="zsk" style="width:' + (56 + i * 7 % 30) + '%"></span></span><span class="m"><span class="zsk" style="width:' + (44 + i * 11 % 36) + '%"></span></span></li>';
      return '<section class="zw" aria-busy="true"><div class="zhh"><h2>' + nm + '</h2></div><ul class="zr">' + h + '</ul></section>';
    }
    if (!a.length) return '';
    wr = wrongs(x); c = gu ? null : chunk(x);
    if (wr.length) { cur = wr; t = '틀린 어휘 ' + wr.length; }
    else if (c && a.length > STEP) { cur = a.slice(c.a, c.b); t = '지금 외울 ' + cur.length + '개'; }
    else { cur = a; t = ''; }
    if (t && cur.length < a.length) alt = x.hz.all ? t : '모두 ' + a.length + '개';
    if (x.hz.all || !t) { cur = a; t = '모두 ' + a.length + '개'; }
    h = '<section class="zw" aria-labelledby="zH"><div class="zhh"><h2 id="zH">' + t + '</h2>' + (alt ? '<button type="button" data-act="s1Zall">' + alt + SV.cv + '</button>' : '') + '</div>' +
      '<div class="zsg" role="group" aria-label="목록 보기">' + seg(x, 'a', '모두') + seg(x, 'm', gu ? '우리말 가림' : '뜻 가림') + seg(x, 'e', '영어 가림') + '</div><ul class="zr' + (gu ? ' gu' : '') + '">';
    for (i = 0; i < cur.length; i += 1) h += row(x, cur[i]);
    return h + '</ul></section>';
  }
  function seg(x, v, t) { return '<button type="button" data-act="s1Zc" data-v="' + v + '" aria-pressed="' + (x.hz.cov === v ? 'true' : 'false') + '"><span>' + t + '</span></button>'; }
  function paint(err) {
    var x = W(), s = x.s, n = +s.n || 0, nx = next(x), gu = x.kind === 'gu', tt = gu ? '' : timeTx(s), sub,
      again = !gu && s.me && s.me.test === 'pass' && window.__lecPvSee && window.__lecPvTry;   /* 선생님이 «학생으로 보기»에서 해 볼 때만: 통과한 세트의 시험도 바로 */
    sub = gu ? n + '문장' : n + '개' + (+s.test_n > 0 && +s.test_n < n ? ' · 시험 ' + (+s.test_n) + '문제' : '') + ' · ' + pcOf(s) + '점부터 통과';
    page(head('목록') + H.cdx(x.kind, s.title, sub + (tt ? '</p><p class="smt z2">' + tt : ''), '<div class="zst' + (x.kind === 'voc' && H.rx(s) ? ' n3' : '') + '">' + stats(x) + '</div>') +
      '<p class="err" id="sErr" role="alert">' + esc(err && (x.items || x.hx !== err) ? err : '') + '</p>' + list(x) +
      (nx.tq ? '<button class="ztx" type="button" data-act="s1test">바로 시험 보기</button>' : (again ? '<button class="ztx" type="button" data-act="s1test">시험 다시 보기</button>' : '')) +
      '<div class="zsp"></div><div class="zft st">' + (nx.q ? '<p class="zq1 k" style="margin:0 0 12px">' + esc(nx.q) + '</p>' : '') +
      '<button class="btn-fill" type="button" data-act="s1' + nx.a + '"' + (nx.w ? ' data-w="1"' : '') + (nx.z != null ? ' data-z="' + nx.z + '"' : '') + (nx.off ? ' disabled' : '') + '>' + esc(nx.t) + '</button></div>', 'zhm');
    stack();
  }

  /* ------------------------------------------------------------ 외우기 → 고르기 → 쓰기 */
  function flow(wr) {
    var x = W();
    H.mem(function (tap) {
      var c, a = [], i, j, g = [], ks;
      if (x.kind === 'voc') keyKind(x);
      if (wr) { c = wrongs(x); for (i = 0; i < c.length; i += 1) a.push(c[i].k); }
      else { c = chunk(x); if (c) { for (i = c.a; i < c.b; i += 1) a.push(x.items[i].k); } }
      if (!a.length) { home(''); return; }
      for (i = 0; i < a.length; i += STEP) { ks = []; for (j = i; j < Math.min(a.length, i + STEP); j += 1) ks.push(a[j]); g.push(ks); }
      if (g.length > 1 && g[g.length - 1].length < 4) { ks = g.pop(); g[g.length - 1] = g[g.length - 1].concat(ks); }   /* 마지막에 한두 개만 남지 않게 */
      x.fl = { g: g, i: 0, st: 0, w: wr ? sigOf(c) : '' };
      try { w.scrollTo(0, 0); } catch (e) { /* 없음 */ }
      group(tap);
    });
  }
  /* FD1 다음 세트 카드의 «외우기» = 첫 화면을 거치지 않고: 틀린 어휘 › 아직 안 본 묶음 › 처음부터 */
  function mem() { H.mem(function () { var x = W(); if (wrongs(x).length) flow(true); else if (chunk(x)) flow(false); else H.mem(); }); }
  function group(tap) {
    var x = W(), f = x.fl, ks = f.g[f.i], sub = [], i, q;
    for (i = 0; i < ks.length; i += 1) sub.push(x.byK[ks[i]]);
    q = f.w ? ks.slice() : L.setLeft(sub, x.cards, H.day(), x.mag);   /* 오늘 이미 «알아요» 한 것은 건너뜀(그만두었다가 이어 할 때) */
    f.st = 0;
    if (!q.length) { drill(1); return; }
    x.mode = 'mem'; x.q = q; x.tot = q.length; x.times = {}; x.marks = {}; x.rm = {}; x.flip = false;
    if (x.nth == null) x.nth = 0;
    H.memDraw(tap);
  }
  /* 어휘가 문장에서 바뀐 꼴인지: studied(study) · stopped(stop) · making(make) · leaves(leaf) */
  function sameW(a, t) {
    var i = 0, x, y;
    a = a.toLowerCase(); t = t.toLowerCase();
    if (a === t) return true;
    while (i < a.length && a.charAt(i) === t.charAt(i)) i += 1;
    x = a.slice(i); y = t.slice(i);
    if (i < 2) return false;
    if (!x) return /^(?:s|es|d|ed|ing|r|er|st|est|n|en|ly)$/.test(y) || (y.charAt(0) === a.charAt(a.length - 1) && /^.(?:ed|ing|er|est)$/.test(y));
    return x === 'y' ? /^(?:ies|ied|ier|iest|ily)$/.test(y) : x === 'e' ? y === 'ing' : x === 'f' || x === 'fe' ? y === 'ves' : x === 'ie' && y === 'ying';
  }
  /* { } 가 없는 예문: 그 어휘(바뀐 꼴도)를 찾아 { } 를 붙임. 못 찾으면 그대로 */
  function exMark(e, ww) {
    var re = /[A-Za-z][A-Za-z'’\-]*/g, a = String(ww || '').match(re) || [], t = [], m, i, j, k, f, ok;
    if (!a.length || a.length > 6) return e;
    while ((m = re.exec(e))) t.push([m[0], m.index]);
    for (k = 0; k < 2; k += 1) {
      f = k ? sameW : function (x, y) { return x.toLowerCase() === y.toLowerCase(); };
      for (i = 0; i + a.length <= t.length; i += 1) {
        for (ok = true, j = 0; ok && j < a.length; j += 1) ok = f(a[j], t[i + j][0]);
        if (ok) { m = t[i + a.length - 1]; m = m[1] + m[0].length; return e.slice(0, t[i][1]) + '{' + e.slice(t[i][1], m) + '}' + e.slice(m); }
      }
    }
    return e;
  }
  function exHTML(ex, ww) {
    var p, e, i, h = '', m;
    if (!ex) return '';
    p = String(ex).split('\n'); e = p[0];
    if (!/[{}]/.test(e)) e = exMark(e, ww);
    m = e.split(/\{([^{}]*)\}/);   /* 짝이 맞는 { } 만 굵게 */
    for (i = 0; i < m.length; i += 1) h += i % 2 ? '<b>' + esc(m[i]) + '</b>' : esc(m[i].replace(/[{}]/g, ''));
    p = p.slice(1).join(' ').replace(/^\s+|\s+$/g, '');
    return '<span class="zex"><span lang="en">' + h + '</span>' + (p ? '<small>' + esc(p) + '</small>' : '') + '</span>';
  }
  /* 카드 한 장(memDraw 가 부름) · 뒤 = 영어 작게 · 뜻 · 가는 줄 · 예문 */
  function cardPg(it, at, no, fs) {
    var x = W(), f = x.fl, ww = String(it.w || ''), m = String(it.m || ''), e = String(it.ex || '').split('\n')[0].replace(/[{}]/g, ''), b, i;
    page((f ? head('그만', '외우기', at + ' / ' + x.tot) + bar3(0, at / x.tot) : head('그만', '외우기', at + ' / ' + x.tot, Math.round((at - 1) * 100 / x.tot))) +
      '<p class="vnos" id="vNos"' + (no ? '' : ' hidden') + '>' + esc(H.noTx()) + '</p>' +
      '<div class="vcard' + (x.flip ? ' on' : '') + '" id="vCard" data-act="s1flip" role="button" tabindex="0" aria-pressed="' + (x.flip ? 'true' : 'false') + '" aria-label="' + esc(x.flip ? ww + ' ' + m : ww) + '">' +
      '<button class="vsay" id="vSay" type="button" data-act="s1say" aria-label="발음 듣기"' + (no ? ' hidden' : '') + '>' + H.icon('vol', 22) + '</button>' + H.memAuto(no) +
      '<span class="vf' + fs + '" aria-hidden="true"><span class="vw">' + esc(ww) + '</span>' + (x.nth < 3 ? '<span class="vhint">눌러서 뜻 보기</span>' + (H.noMo() || !w.PointerEvent ? '' : '<span class="vswh">옆으로 밀어도 돼요</span>') : '') + '</span>' +
      '<span class="vb" aria-hidden="true"><span class="ve">' + esc(ww) + '</span><span class="vm">' + esc(m) + '</span>' + exHTML(it.ex, ww) + '</span></div>' +
      '<div class="vbtns"><button class="btn-line" type="button" data-act="s1no">다시</button><button class="btn-fill" type="button" data-act="s1yes">알아요</button></div>', 'zq');
    if (e) { b = document.createElement('span'); b.id = 'zExA'; b.className = 'sr'; b.textContent = e; i = $('vCard'); if (i) { i.parentNode.insertBefore(b, i.nextSibling); i.setAttribute('aria-describedby', 'zExA'); } }
  }
  /* 외우기 판이 끝남: 표시를 저장(지금 규칙) → 고르기 · 막대에서 연 외우기만은 지금 끝 화면 */
  function memEnd() {
    var x = W(), k, ag;
    if (!x.fl) return false;
    ag = x.mag || (x.mag = {});
    for (k in x.rm) { if (has(x.rm, k)) { if (x.rm[k] === 1) delete ag[k]; else ag[k] = 1; } }
    keep(x);
    drill(1);
    return true;
  }
  function keep(x) {
    x.mode = 'memsave'; x.sv = (x.sv || 0) + 1;
    H.memSave(function () { x.sv -= 1; if (W() === x && x.mode === 'zhome' && !x.sv && H.S.setDirty) fresh(); });
  }
  function drill(st) {
    var x = W(), f = x.fl, ks = f.g[f.i], q = [], i, j, t, o;
    f.st = st;
    for (i = 0; i < ks.length; i += 1) {
      j = idxOf(x, ks[i]);
      if (st === 1) { o = L.setChoices(x.items, j); if (o) q.push({ j: j, o: o, n: 0 }); } else q.push({ j: j, n: 0 });
    }
    for (i = q.length - 1; i > 0; i -= 1) { j = Math.floor(Math.random() * (i + 1)); t = q[i]; q[i] = q[j]; q[j] = t; }
    if (!q.length) { if (st === 1) drill(2); else grpEnd(); return; }   /* 뜻이 네 가지가 안 되는 세트 = 고르기 없이 */
    f.q = q; f.n = q.length; f.d = 0; f.fb = null; f.s = (f.s || 0) + 1;
    x.mode = st === 1 ? 'zp' : 'zw';
    draw();
  }
  function idxOf(x, k) { var i; for (i = 0; i < x.items.length; i += 1) { if (x.items[i].k === k) return i; } return 0; }
  function grpEnd() {
    var x = W(), f = x.fl, o;
    if (f.i + 1 < f.g.length) { f.i += 1; group(false); return; }
    if (f.w) { o = load(K_WD); o[x.id] = f.w; save(K_WD, o); }
    home('');
  }
  function draw() {
    var x = W(), f = x.fl, q = f.q[0], it = x.items[q.j], fb = f.fb, at = f.d + 1, h;
    f.at = Date.now();
    h = head('그만', f.st === 1 ? '고르기' : '쓰기', at + ' / ' + f.n) + bar3(f.st, at / f.n);
    if (f.st === 1) {
      page(h + '<div class="sq zc"><div class="zt"></div><p class="sqw" lang="en">' + esc(it.w) + '</p><div class="zb"></div></div>' + opts(q.o, fb, it.m, 'Zp') +
        '<p class="sfb zfb' + (fb && fb.ok ? ' ok' : '') + '" id="sFb" role="status">' + (fb ? (fb.ok ? '맞아요' : '') : '') + '</p>', 'zq');
    } else {
      write(h, { sub: '뜻을 보고 영어로 써요', main: '<p class="zm">' + esc(it.m) + '</p>', fb: fb, chk: 'Zok', nxt: 'Zok', id: 'zIn', lab: '영어로 쓰기', ky: kyOf(x) });
    }
    fit();
  }
  function done(ok, v, sel) {
    var x = W(), f = x.fl, q = f.q[0], it = x.items[q.j], n = f.s;
    f.fb = { ok: ok, a: f.st === 1 ? it.m : it.w, v: v, sel: sel };
    f.s = n += 1;
    draw();
    if (ok || f.st === 1) H.wt(function () { if (W() === x && x.fl === f && f.s === n) step(); }, ok ? 800 : 1600);
  }
  function step() {
    var x = W(), f = x.fl, q = f.q.shift();
    f.s += 1;
    if (!f.fb.ok && q.n < 2) { q.n += 1; if (q.o) q.o = L.setChoices(x.items, q.j) || q.o; f.q.push(q); } else f.d += 1;   /* 틀린 것은 끝에 다시(세 번까지) */
    f.fb = null;
    if (f.q.length) { draw(); return; }
    if (f.st === 1) drill(2); else grpEnd();
  }

  /* 보기 넷 · 답한 뒤 맞음 · 틀림 표시는 지금 꼴 */
  function opts(o, fb, ans, act) {
    var h = '<div class="sopts' + (fb ? ' fbin' : '') + '" role="group" aria-label="보기">', i, c;
    for (i = 0; i < o.length; i += 1) {
      c = '';
      if (fb) { if (L.setNorm(o[i]) === L.setNorm(ans)) c = ' ok'; else if (i === fb.sel && !fb.ok) c = ' no'; }
      h += '<button class="sopt' + c + '" type="button" data-act="s1' + act + '" data-i="' + i + '"' + (fb ? ' disabled' : '') + '>' + esc(o[i]) + (c ? H.mk[c] : '') + '</button>';
    }
    return h + '</div>';
  }

  /* ------------------------------------------------------------ 쓰기 칸과 화면 속 영어 자판
     손가락 화면 = 글자 칸(기기 자판이 올라오지 않음) + 아래 자판 · 마우스 화면 = 실제 입력 칸 · 자판에 없는 글자(숫자 · 쉼표 …)가 답에 든 세트 = 기기 자판
     ky: 0 글자만 · 1 붙임표도 · 2 기기 자판 · 3 모름(쌓인 오답 · 다른 기기에서 이어 보기) = 붙임표와 «폰 자판» 글쇠도 */
  function keyKind(x) {
    var i, v = 0, s, o;
    for (i = 0; i < x.items.length; i += 1) {
      s = String(x.items[i].w || '').replace(/[\/()~]/g, ' ').replace(/[‘’]/g, '\'').replace(/\.\s*$/, '');
      if (/[^A-Za-z' \s\-]/.test(s)) { v = 2; break; }
      if (/-/.test(s)) v = 1;
    }
    o = load(K_KY); s = String(x.id);
    if ((has(o, s) ? o[s] : -1) !== v) { o[s] = v; save(K_KY, o); }
  }
  function kyOf(x) { var o = load(K_KY); return x.kind === 'voc' && has(o, String(x.id)) ? +o[String(x.id)] || 0 : 3; }
  function len(v) { return v.length > 30 ? ' l2' : (v.length > 15 ? ' l1' : ''); }
  function field(id, lab, v, bad, ro) {
    return '<input class="zx' + (bad ? ' no' : '') + '" id="' + id + '" type="text" maxlength="200" autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false" enterkeyhint="done" lang="en" aria-label="' + lab + '" value="' + esc(v) + '"' + (ro ? ' readonly' : '') + '>';
  }
  function write(h, o) {
    var fb = o.fb, v = fb ? (fb.v === '-' ? '' : String(fb.v == null ? '' : fb.v)) : String(o.v || ''), pad = H.touch() && o.ky !== 2, bad = fb && !fb.ok, x, fbh;
    fbh = fb ? (fb.ok ? '맞아요' : (fb.v === '-' ? '<span class="sfa">' + (fb.late ? '시간이 다 됐어요<br>' : '') + '바른 답 <b class="sdr">' + esc(fb.a) + '</b></span>' : (fb.late ? '<span class="zlt">시간이 다 됐어요</span>' : '') + H.diff(fb.v, fb.a))) : '';
    h += '<div class="sq zc' + (o.tm ? ' tm' : '') + '"><div class="zt">' + (o.cap || '') + '</div><p class="zs">' + o.sub + '</p>' + o.main +
      (pad ? '<div class="zx' + len(v) + (fb ? ' h' : '') + (bad ? ' no' : '') + '" id="zX" role="img" aria-label="' + esc(o.lab + ' ' + v) + '" lang="en"><span>' + esc(v) + '</span><i></i></div><input type="hidden" id="' + o.id + '" value="' + esc(v) + '">'
        : field(o.id, o.lab, v, bad, fb)) +
      '<p class="sfb' + (fb && fb.ok ? ' ok' : '') + '" id="sFb" role="status">' + fbh + '</p><div class="zb">' + (o.note || '') + '</div>' + (o.tm || '') + '</div>';
    x = '<button class="btn-fill" type="button" data-act="s1' + (bad ? o.nxt : o.chk) + '"' + (fb && fb.ok ? ' disabled' : '') + '>' + (bad ? '다음' : '확인') + '</button>';
    page(h + (pad ? '<div class="zpad" id="zPad" role="group" aria-label="영어 자판">' + keys('qwertyuiop') + keys('asdfghjkl') + '<div>' + key('\'', '’', 'o', '작은따옴표') + kset('zxcvbnm') + key('<', SV.del, 'o', '지우기') + '</div>' +
      '<div class="g' + (o.ky === 3 ? ' k3' : '') + '">' + (o.ky === 3 ? '<button class="kb" type="button" data-act="s1Zkb">폰 자판</button>' : '') + key(' ', '띄어쓰기', 'sp', '') + (o.ky === 1 || o.ky === 3 ? key('-', '-', 'hy', '붙임표') : '') + x + '</div></div>' : '<div class="zft">' + x + '</div>'), 'zq wr');
    x = $(o.id);
    if (!pad && x) {
      if (fb && !fb.ok && !H.touch()) x = app().querySelector('.zft .btn-fill');
      try { x.focus(); if (v && !fb && x.setSelectionRange) x.setSelectionRange(v.length, v.length); } catch (e) { /* 없음 */ }
    }
  }
  /* «폰 자판» = 이 자리에서 기기 자판 칸으로(친 데까지 그대로 · 답 시간은 이어서 감 · 이 판을 나갈 때까지) · 누른 그 자리에서 초점(아이폰) */
  function phone() {
    var x = W(), t = x.t, i = inp(), z = $('zX'), p = $('zPad'), d, f;
    if (!t || !i || !z || !p || !canType()) return;
    t.kd = 1;
    d = document.createElement('div'); d.innerHTML = field(i.id, '영어로 쓰기', String(i.value || ''), false, false); d = d.firstChild;
    f = document.createElement('div'); f.className = 'zft'; f.appendChild(p.querySelector('.btn-fill'));
    i.parentNode.removeChild(i); z.parentNode.replaceChild(d, z); p.parentNode.replaceChild(f, p);
    try { d.focus(); d.setSelectionRange(d.value.length, d.value.length); } catch (e) { /* 없음 */ }
    fit();
  }
  function key(k, t, c, lab) { return '<button class="' + c + '" type="button" data-act="s1Zk" data-k="' + esc(k) + '"' + (lab ? ' aria-label="' + lab + '"' : '') + '>' + t + '</button>'; }
  function kset(s) { var i, h = ''; for (i = 0; i < s.length; i += 1) h += key(s.charAt(i), s.charAt(i), 'l', ''); return h; }
  function keys(s) { return '<div>' + kset(s) + '</div>'; }
  function inp() { return $('sIn') || $('zIn'); }
  function canType() {
    var x = W(), t = x && x.t;
    if (!x) return false;
    if (x.mode === 'zw') return !!x.fl && !x.fl.fb;
    return x.mode === 't' && !!t && !t.busy && !t.fb && t.sv == null && (t.ph === 'q' || t.ph === 'aq');
  }
  function type(k) {
    var i = inp(), z = $('zX'), v, fb = $('sFb');
    if (!i || !z || !canType()) return;
    v = String(i.value || '');
    if (k === '<') v = v.slice(0, -1);
    else if (v.length < 200 && !(k === ' ' && (!v || /\s$/.test(v)))) v += k;
    i.value = v;
    z.firstChild.textContent = v;
    z.className = 'zx' + len(v);
    z.setAttribute('aria-label', '영어로 쓰기 ' + v);
    if (fb && /\ber\b/.test(fb.className)) { fb.className = 'sfb'; fb.textContent = ''; }
    keepD(v);
  }
  /* 두 손가락으로 빨리 치면 «누름(click)»이 안 오는 폰이 있음 → 닿는 순간 침 · 읽어 주기로 누른 것(닿음 소식이 없음)은 누름으로 */
  document.addEventListener('pointerdown', function (e) {
    var b = e.target && e.target.closest ? e.target.closest('#zPad [data-act=s1Zk]') : null;
    if (!H || !b || (e.pointerType === 'mouse' && e.button !== 0)) return;
    hold(0); KEYP.push({ b: b, t: Date.now() }); if (KEYP.length > 12) KEYP.shift();
    b.className += ' dn';
    setTimeout(function () { b.className = b.className.replace(' dn', ''); }, 110);
    type(attr(b, 'data-k'));
    if (attr(b, 'data-k') === '<') hold(400, b);
  });
  /* 지우기를 길게 누름 = 이어서 지움 · 손을 떼면 멈춤 */
  function hold(ms, b) {
    clearTimeout(HOLD);
    if (ms) HOLD = setTimeout(function () { if (document.body.contains(b) && canType() && !document.hidden) { type('<'); hold(60, b); } }, ms);
  }
  document.addEventListener('pointerdown', function () { DN = Date.now(); }, true);
  document.addEventListener('pointerup', function () { DN = 0; hold(0); }, true);
  document.addEventListener('pointercancel', function () { DN = 0; hold(0); }, true);
  /* 기기 자판으로 친 것도 적어 둠(나갔다 와도 친 데까지) */
  document.addEventListener('input', function (e) { if (H && W() && e.target && e.target.id === 'sIn') keepD(e.target.value); });
  function keepD(v) { var t = W().t, r; if (W().mode === 't' && t && t.sc && canType()) { r = rec(t, t.i); if (r) { r.d = v; note(t, r); } } }
  /* 붙인 자판(블루투스)도 그대로 침 · 한글 상태면 글쇠 자리로 */
  document.addEventListener('keydown', function (e) {
    var k = e.key || '', x, m, en = k === 'Enter' || e.keyCode === 13;
    if (!H || !W() || e.ctrlKey || e.metaKey || e.altKey) return;
    x = W();
    if (e.target && e.target.id === 'zIn') { if (en && !e.isComposing && e.keyCode !== 229) { e.preventDefault(); ok(); } return; }
    if (!$('zPad') || (e.target && /^(INPUT|TEXTAREA)$/.test(e.target.tagName || ''))) return;
    if ((en || k === ' ') && e.target && e.target.tagName === 'BUTTON' && !e.target.closest('#zPad')) return;   /* 다른 단추에 초점 = 그 단추 */
    if (en) { e.preventDefault(); if (e.repeat) return; m = app().querySelector('#zPad .btn-fill'); if (m) m.click(); return; }
    m = /^Key([A-Z])$/.exec(e.code || '');
    k = /^[a-zA-Z]$/.test(k) ? k.toLowerCase() : (m ? m[1].toLowerCase() : (k === 'Backspace' ? '<' : (k === ' ' || k === '\'' || k === '-' ? k : '')));
    if (!k) return;
    e.preventDefault(); type(k);
  });
  /* 쓰기 연습 «확인» · «다음» */
  function ok() {
    var x = W(), f = x.fl, i = $('zIn'), v, fb;
    if (x.mode !== 'zw' || !f || Date.now() - f.at < 250) return;
    if (f.fb) { if (!f.fb.ok) step(); return; }
    v = String((i && i.value) || '').replace(/^\s+|\s+$/g, '');
    if (!v) { fb = $('sFb'); if (fb) { fb.className = 'sfb er'; fb.textContent = '먼저 영어를 써요'; } return; }
    done(!!L.setMatch(v, x.items[f.q[0].j].w), v, -1);
  }

  /* 글 크기 · 높이: 큰 것부터 넣어 보고 화면을 넘지 않는 첫 크기 · 그래도 넘으면(긴 문장 + 긴 해설 + 작은 폰) 카드 안에서 밀어 봄 → 단추는 늘 화면 안 */
  function fit() {
    var c = app().querySelector('.zc'), sw = app().querySelector('.lx .sw'), z = ['', 'f1', 'f2', 'f3'], i, ht, ov, wd;
    if (!c || !sw) return;
    c.style.height = '';
    c.className = c.className.replace(/ (lk|f\d)/g, '');
    ht = Math.min(w.innerHeight || 0, parseFloat(getComputedStyle(sw).minHeight) || 1e4);
    wd = c.querySelector('.sqw,.zm');
    for (i = 0; i < 4; i += 1) {
      c.className = c.className.replace(/ f\d/, '') + (z[i] ? ' ' + z[i] : '');
      if (sw.offsetHeight <= ht + 1 && c.scrollHeight <= c.clientHeight + 1 && (!wd || wd.scrollWidth <= wd.clientWidth + 1)) return;
    }
    ov = sw.offsetHeight - ht;
    if (ov > 0 && c.offsetHeight - ov >= 120) { c.style.height = (c.offsetHeight - ov) + 'px'; c.className += ' lk'; wd = c.querySelector('.sx,.sdf,.sfa'); if (wd) c.scrollTop = Math.max(0, wd.offsetTop - c.clientHeight + wd.offsetHeight + 40); }
  }
  w.addEventListener('resize', function () { var x = H && W(); if (x && (x.mode === 'zp' || x.mode === 'zw' || x.mode === 't')) fit(); else if (x && (x.mode === 'zhome' || x.mode === 'res')) stack(); });
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () { if (H && W()) stack(); });

  /* ------------------------------------------------------------ 시험 · 문법 · 쌓인 오답(문항 · 답 · 차례는 모두 class.html 의 것) */
  function test() {
    var x = W(), t = x.t, ag = t.ph === 'aq' || t.ph === 'as', idx = H.idx(t), q = t.q[idx] || {}, gram = H.gram(t, q), fb = t.fb, pos = ag ? t.agDone : t.pos, of = ag ? t.agN : t.n,
      c = q.f === 'c', cap = '', nt = '', h, gp, o, sec, tm = '', b;
    t.gate = false;
    if (fb && !ag && t.to === idx) fb.late = true;
    if (!fb) t.sv = null;
    sec = !ag && t.kind !== 'due' ? L.setSec(t.sec, c ? 'c' : 'w') : 0;
    t.sc = fb ? 0 : sec;
    h = head('그만', t.kind === 'due' ? '쌓인 오답' : (x.kind === 'gram' ? '문법 연습' : '어휘 시험'), Math.min(pos + 1, of) + ' / ' + of, of ? Math.round(pos * 100 / of) : 0);
    if (ag) cap = '<p class="k">틀린 문제 한 번 더</p><p>점수에는 안 들어가요</p>';
    else if (t.kind === 'test' && t.round > 1 && !t.draw) cap = '<p>다시 보기 · 틀린 것은 직접 써요</p>';
    if (t.kind === 'due' && q.t) cap += '<p>' + esc(q.t) + '</p>';
    if (!ag && t.first && t.pos === 0) nt = H.note(t);
    if (sec) tm = '<span class="sr">답 시간 ' + sec + '초</span><span class="ztm" aria-hidden="true"><i id="zTm"' + (fb ? ' style="visibility:hidden"' : '') + '></i></span>';
    if (gram) gp = L.gramParts(String(q.p || '')) || {};
    if (c) {
      o = H.opts(t, q);
      b = gram ? '<p class="sqg">' + H.gesc(gp.pre, 1) + '<span class="sslot' + (fb ? ' ok' : '') + '">' + (fb ? esc(fb.a) : '?') + '</span>' + H.gesc(gp.post, 0) + '</p>' : '<p class="sqw" lang="en">' + esc(q.p || '') + '</p>';
      page(h + '<div class="sq zc' + (sec ? ' tm' : '') + '"><div class="zt">' + cap + (gram ? '<p>알맞은 말을 골라요</p>' : '') + '</div>' + b + '<div class="zb" id="sWhy">' + (fb && !fb.ok && gram ? H.xbox(fb.pt, fb.x) : nt) + '</div>' + tm + '</div>' +
        opts(o, fb, fb && fb.a, 'opt') + '<p class="sfb zfb' + (fb && fb.ok ? ' ok' : '') + '" id="sFb" role="status">' + (fb ? (fb.ok ? '맞아요' : (fb.late ? '시간이 다 됐어요' : '')) : '') + '</p>' +
        (fb && !fb.ok && gram ? '<div class="zft"><button class="btn-fill" type="button" data-act="s1next"' + (fb.pt || fb.x ? ' aria-describedby="sWhy"' : '') + '>다음</button></div>' : ''), 'zq');
      t.fbNew = false;
      b = app().querySelector('.zc');
      if (gram && b) H.slot(b, o);
      b = fb && !fb.ok ? app().querySelector('[data-act=s1next]') : null;
      if (b) { try { b.focus({ preventScroll: true }); } catch (e) { /* 없음 */ } }
    } else {
      b = gram ? '<p class="sqg">' + H.gesc(gp.pre, 1) + '<span class="sund">' + esc(gp.mid || '') + '</span>' + (fb ? ' <span class="sfix">' + esc(fb.a) + '</span>' : '') + H.gesc(gp.post, 0) + '</p>' : '<p class="zm">' + esc(q.p || '') + '</p>';
      write(h, { cap: cap, sub: gram ? '밑줄 친 말을 바르게 고쳐 써요' : '뜻을 보고 영어로 써요', main: b, fb: fb, v: fb || !sec ? '' : draft(t, idx), chk: 'chk', nxt: 'next', id: 'sIn', lab: gram ? '고쳐 쓴 말' : '영어로 쓰기',
        note: fb && !fb.ok && gram ? H.xbox(fb.pt, fb.x) : (fb ? '' : nt), tm: tm, ky: t.kd ? 2 : gram ? (/[^A-Za-z' \-]/.test(String(gp.mid || '').replace(/[‘’]/g, '\'')) ? 2 : 1) : kyOf(x) });
    }
    fit();
    t.at = Date.now();
    TM += 1;
    if (sec && !fb) clock(t, idx, sec, TM);
  }

  /* ------- 답 시간(ans_t 를 정한 시험만): 문제가 보이기 시작한 때를 이 기기에 적어 둠 → 나갔다 오거나 화면이 꺼졌다 켜져도 이어서 줄어듦
     다 되면 친 데까지(빈칸이면 -) 보냄 · 한 번 보낸 답은 적어 두고 못 갔으면 그 답 그대로 다시 보냄(인터넷 때문에 틀린 것이 되지 않게) */
  function rec(t, i) { var r = load(K_TM).r; r = has(r, String(t.id)) ? r[String(t.id)] : null; return r && r.i === i ? r : null; }
  function note(t, r) {   /* 판마다 따로 · 최근 네 판까지 */
    var o = load(K_TM), k, a = [];
    if (!o.r || typeof o.r !== 'object') o = { r: {} };
    r.z = Date.now(); o.r[String(t.id)] = r;
    for (k in o.r) { if (has(o.r, k)) a.push(k); }
    a.sort(function (p, q) { return (+(o.r[q] || {}).z || 0) - (+(o.r[p] || {}).z || 0); });
    for (k = 4; k < a.length; k += 1) delete o.r[a[k]];
    save(K_TM, o);
  }
  function draft(t, i) { var o = rec(t, i); return o && o.d ? o.d : ''; }
  function clock(t, i, sec, no) {
    var o = rec(t, i), now = Date.now();
    if (!o) {
      if (document.hidden) { H.wt(function () { if (TM === no) clock(t, i, sec, no); }, 300); return; }   /* 아직 안 보임 = 시간이 안 감 */
      o = { i: i, at: now }; note(t, o);
    }
    if (o.at > now) { o.at = now; note(t, o); }
    if (o.v != null) { if (o.l || o.v === '-') t.to = i; push(t, String(o.v)); return; }   /* 보냈는데 답을 못 받은 채 나갔음 */
    tick(t, i, sec, no, o.at);
  }
  function tick(t, i, sec, no, at) {
    var left = at + sec * 1000 - Date.now(), b = $('zTm'), v, o;
    if (TM !== no || !W() || W().t !== t || t.fb || t.busy || t.sv != null) return;
    if (b) b.style.transform = 'scaleX(' + Math.max(0, Math.min(1, left / (sec * 1000))).toFixed(4) + ')';
    if (left <= 0) {
      v = $('sIn') ? String($('sIn').value || '').replace(/^\s+|\s+$/g, '') : '';
      t.to = i; o = rec(t, i); if (o) { o.l = 1; note(t, o); }
      push(t, v || '-');
      return;
    }
    H.wt(function () { tick(t, i, sec, no, at); }, H.noMo() ? Math.min(1000, left) : Math.min(100, left));
  }
  function push(t, v) { t.sv = v; H.send(v, -1); }
  document.addEventListener('visibilitychange', function () {
    var x = H && W(), t = x && x.t, no;
    if (document.hidden || !x || x.mode !== 't' || !t || !t.sc || t.fb || t.busy || t.sv != null) return;
    no = TM += 1;
    clock(t, t.i, t.sc, no);   /* 돌아온 바로 그때 셈(숨은 동안 늦춰진 시계를 기다리지 않음) */
  });
  /* tSend 가 보내기 직전에 부름 */
  function sent(v) {
    var t = W().t, o;
    if (!t || !t.sc) return;
    t.sv = v;
    o = rec(t, t.i) || { i: t.i, at: Date.now() };
    o.v = v; note(t, o);
  }
  /* 못 보냄: 답 시간이 있는 시험은 보낸 답을 그대로 두고 «다시 보내기» 하나 · 없는 시험은 지금처럼 다시 고르거나 «확인» */
  function fail() {
    var x = W(), t = x && x.t, bs, i, p, c;
    if (!t || !t.sc || t.sv == null) return;
    bs = app().querySelectorAll('.sopt'); for (i = 0; i < bs.length; i += 1) bs[i].disabled = true;
    p = $('zPad'); c = p ? p.querySelector('.btn-fill') : app().querySelector('.zft .btn-fill');
    if (!c) { p = document.createElement('div'); p.className = 'zft'; p.innerHTML = '<button class="btn-fill" type="button"></button>'; app().querySelector('.lx .sw').appendChild(p); c = p.firstChild; }
    c.disabled = false; c.setAttribute('data-act', 's1Zre'); c.textContent = '다시 보내기';
    i = $('sIn'); if (i && i.type !== 'hidden') i.readOnly = true;
    fit();
  }

  /* ------------------------------------------------------------ 결과: «83점 · 통과까지 7점» 또는 «통과» · 틀린 것 · 다음 할 일 하나 */
  function score(x, t) {
    var e = t.end, all = x.kind === 'voc' && !e.draw, of = all ? (+e.total || t.total) : (+e.n || t.n), got = all ? (+e.kn || 0) : (+e.sc || 0);
    return { of: of, got: got, pct: of ? Math.floor(got * 100 / of) : 0 };
  }
  /* 새 묶음이 오기 전까지 첫 화면이 볼 값 · 못 통과 = «틀린 것을 외웠음» 표시를 지움(같은 어휘를 또 틀려도 다시 외우기부터) */
  function mark(x, t) {
    var e = t.end, m;
    if (!x.s) return;
    m = x.s.me = x.s.me || {};
    m.test = e.pass ? 'pass' : 'fail'; m.tn = (+m.tn || 0) + 1; m.best = Math.max(+m.best || 0, score(x, t).pct);
    if (x.kind === 'voc' && !e.pass && e.next !== 'retake') m.left = 0;
    miss(x, t);
  }
  function miss(x, t) {
    var o = load(K_WD);
    if (x.kind === 'voc' && !t.end.pass && has(o, String(x.id))) { delete o[x.id]; save(K_WD, o); }
  }
  /* 답이 가는 중에 «그만»으로 나온 뒤 그 답이 돌아옴(tSend 가 부름 · r 없음 = 못 보냄) · 마지막 답이면 그 결과로 첫 화면을 다시 그림 */
  function late(t, r) {
    var x = W();
    if (!x || !t || x.pend !== t) return false;
    x.pend = null;
    if (r && r.ok && r.end) { t.end = r.end; mark(x, t); }
    if (x.mode === 'zhome') { if (!x.items && !x.hl && !openTry(x)) items(x); again(); if (!x.sv) fresh(); }
    return true;
  }
  function result() {
    var x = W(), t = x.t, e = t.end, voc = x.kind === 'voc', of, got, pct, pass = !!e.pass, pc = L.setPc(t.pc != null ? t.pc : (x.s && x.s.pass_pc)), h, wr = [], j, a, q, rx, ft = '', l = '', n, f1, c1;
    q = score(x, t); of = q.of; got = q.got; pct = q.pct;
    for (j = 0; j < t.n; j += 1) { a = t.ans[t.ord[j]]; if (a && !a.r) wr.push(t.ord[j]); }
    n = wr.length;
    c1 = pass && H.cel && H.cel.ok('set') && H.first(x.id);   /* CEL(12-30) 처음 통과 = 막대가 줄을 넘는 순간 물고기가 카드 위로 · mark 가 통과로 적기 전에 */
    f1 = pass && voc && !c1 && H.pass1 ? H.pass1(x.id) : '';   /* 그 그림을 아직 못 받음 = 전 모양(어휘 첫 통과 = 물고기 · 12-24 확정) */
    mark(x, t);
    h = head('목록') + (c1 ? H.cel.html('set') : '') + '<section class="zrs' + (c1 ? ' ce">' : f1 ? ' f">' + f1 : '">') + '<h1>' + (pass ? '통과' : pct + '점 · 통과까지 ' + Math.max(1, pc - pct) + '점') + '</h1><p>' + (pass ? pct + '점 · ' : '') + of + (voc ? '개' : '문제') + ' 가운데 ' + got + '개 맞았어요</p>' + bar(pct, pc) +
      (+e.ever > 0 ? '<p>틀린 ' + (+e.ever) + '개는 쌓인 오답에 담았어요.</p>' : '') + '</section>';
    if (voc && n) {
      for (j = 0; j < n; j += 1) {
        a = t.ans[wr[j]]; q = t.q[wr[j]] || {};
        l += '<li><span class="e" lang="en">' + esc(q.f === 'c' ? q.p : a.a) + '</span><span class="m">' + esc(q.f === 'c' ? a.a : q.p) + '<small>' + (a.v === '-' ? '답을 못 썼어요' : '내 답 ' + esc(a.v)) + '</small></span></li>';
      }
      l = '<section class="zw" aria-labelledby="zH"><div class="zhh"><h2 id="zH">틀린 어휘 ' + n + '</h2></div><ul class="zr">' + l + '</ul></section>';
    } else if (n) l = H.wrong(t).replace(/내 답 -</g, '답을 못 썼어요<');
    if (pass) {
      rx = voc ? H.rx(x.s) : null;
      if (rx && (rx.a || rx.d < rx.n)) ft = '<button class="btn-fill" type="button" data-act="s1rx">말하기</button>'; else ft = H.passNext();
    } else if (voc) {
      if (e.next === 'retake') l += '<button class="ztx" type="button" data-act="s1retake">바로 다시 시험 보기</button>';
      else ft = '<p class="zq1" style="margin:0 0 12px">시험은 내일 다시 볼 수 있어요.</p>';
      ft += '<button class="btn-fill" id="zWr" type="button" data-act="s1Zfl" data-w="1">틀린 ' + n + '개 외우' + (e.next === 'retake' ? '고 시험 보기' : '기') + '</button>';
    } else ft = '<p class="zq1" style="margin:0 0 12px">내일 다시 볼 수 있어요.</p><button class="btn-fill" type="button" data-act="s1back">목록으로</button>';
    page(h + l + '<div class="zsp"></div><div class="zft st">' + ft + '</div>', 'zhm tres');
    stack();
    try { w.scrollTo(0, 0); } catch (e1) { /* 없음 */ }
    if (c1) H.cel.run('set');
    if (voc && !pass) {   /* 단추의 수 = 이 세트에서 틀린 채 남은 어휘(앞 시험 것까지) */
      items(x, function () { var b = $('zWr'), c = wrongs(x).length; if (b && c && x.mode === 'res') b.textContent = b.textContent.replace(/\d+/, String(c)); });
    }
  }

  /* ------------------------------------------------------------ 나가기: 외우기 · 연습 · 시험 · 구문 연습 · 말하기 → 세트 첫 화면 · true = 여기서 처리 */
  function leave() {
    var x = W(), m = x.mode, t = x.t;
    if (m === 'zp' || m === 'zw') { home(''); return true; }
    if (m === 't' && t && t.end) miss(x, t);   /* 마지막 답 뒤 결과를 안 보고 나감 */
    if (m === 'mem' && x.kind === 'voc') { H.hush(); keep(x); home(''); return true; }
    if (m === 't' && x.kind === 'voc' && t && t.ph !== 'aq' && t.ph !== 'as' && !t.end) {
      x.s.me = x.s.me || {}; x.s.me.test = 'open'; x.items = null; TM += 1; x.pend = t.busy ? t : null;
      home(''); return true;
    }
    if (m === 'gu' && x.kind === 'gu') {
      H.hush(); x.mode = 'gusave'; x.sv = (x.sv || 0) + 1;
      H.guSave(function () { x.sv -= 1; if (W() === x && x.mode === 'zhome' && H.S.setDirty) fresh(); });
      home(''); return true;
    }
    if ((m === 'load' && x.kind === 'gu') || (m === 'tload' && x.kind === 'voc')) { H.cut(); home(''); return true; }   /* 받는 중에 나감 = 늦게 온 답은 버림 */
    if (m === 'rx') { if (w.LecRec) w.LecRec.close(); home(''); return true; }
    return false;
  }

  function click(a, el) {
    var x = W(), k = attr(el, 'data-k'), li, it, i, c, f;
    if (a === 'k') {   /* 닿을 때 이미 친 글쇠의 누름은 버림(느린 폰은 누름이 늦게 옴 · 두 손가락이면 차례가 엇갈려 옴 → 글쇠마다) */
      for (i = 0; i < KEYP.length; i += 1) { if (KEYP[i].b === el && Date.now() - KEYP[i].t < 3000) { KEYP.splice(i, 1); return; } }
      type(k); return;
    }
    if (a === 'kb') { phone(); return; }
    if (a === 'ok') { ok(); return; }
    if (x.busy) return;
    if (a === 'fl') { if (x.mode === 'zhome' || x.mode === 'res') flow(attr(el, 'data-w') === '1'); }
    else if (a === 'p') {
      f = x.fl; i = +attr(el, 'data-i');
      if (x.mode !== 'zp' || !f || f.fb || Date.now() - f.at < 250) return;
      it = x.items[f.q[0].j];
      done(L.setNorm(f.q[0].o[i]) === L.setNorm(it.m), f.q[0].o[i], i);
    }
    else if (a === 'gu') { x.gz = +attr(el, 'data-z') || 0; H.gu(); }
    else if (a === 're') { if (x.mode === 't' && x.t && !x.t.busy && x.t.sv != null) { el.disabled = true; H.send(x.t.sv, -1); } }
    else if (x.mode !== 'zhome') return;
    else if (a === 'all') { x.hz.all = !x.hz.all; again(); c = app().querySelector('[data-act=s1Zall]'); if (c) c.focus({ preventScroll: true }); }
    else if (a === 'c') { x.hz.cov = attr(el, 'data-v') || 'a'; x.hz.op = {}; again(); c = app().querySelector('[data-act=s1Zc][data-v="' + x.hz.cov + '"]'); if (c) c.focus({ preventScroll: true }); }
    else if (a === 'o') {
      it = x.byK && x.byK[k]; li = el.parentNode;
      if (!it) return;
      if (x.hz.op[k]) delete x.hz.op[k]; else x.hz.op[k] = 1;
      f = el.className;
      c = document.createElement('span'); c.innerHTML = cell(x, it, f === 'e' ? 'e' : 'm');
      c = c.firstChild; li.replaceChild(c, el); c.focus({ preventScroll: true });
      li = c.closest('li'); i = li && li.querySelector('.s'); if (i) i.setAttribute('aria-label', sayLab(x, it));
    }
    else if (a === 's') { it = x.byK && x.byK[k]; if (it) H.say(sayArg(x, it)); }
    else if (a === 'ld') { x.hx = ''; again(); items(x); }
  }

  function init(h) {
    H = h; L = h.L;
    if (!L.setPc) { L.setPc = function () { return 90; }; L.setSec = function () { return 0; }; }   /* 올린 직후 몇 분 옛 class-api.js 를 만나도 세트가 열리게(= 90점 · 시간 없음) */
    css();
  }
  w.LecSet = { init: init, open: open, home: home, click: click, leave: leave, card: cardPg, mem: mem, memEnd: memEnd, test: test, result: result, sent: sent, fail: fail, late: late };
})(window);
