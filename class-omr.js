/* 히즈클래스 · OMR 채점의 학생 화면(12-30 · OM1)
   class.html 이 처음 열 때 class-omr-d.js(지문 · 유형 이름) 다음에 한 번 읽음 · ES5 · window.LecOmr = {open(o), close(), hash(h), isOpen(), id()}
   화면: 시작 전 → 푸는 중(시계 · 번호판 · 숫자 다섯) → 결과 → 틀린 문항 다시 풀기(~f) · 확인 시험(#c=) · 여럿일 때 목록(#o=all)
   종이 없는 시험(kd test · SF1 12-31): 푸는 중 = 한 쪽에 한 문항(v 'q') · 답안지(v 'qb' · ~b)에서 번호로 옮기고 채점함 · 저장과 채점은 위와 같은 길
   다시 풀기의 걸음: 근거 문장 → 근거 쓰기(아홉 유형 · 보기 답은 쓴 뒤에만 화면에 넣음) → 어휘 → 다시 고르기
   답은 누르는 대로 이 화면과 이 기기(lec-omr0)에 먼저 남고 바뀐 것만 서버로 감. 끊기면 15초 뒤 다시. 정답은 서버가 채점한 뒤에만 옴.
   시계 = 서버가 준 흐른 초(me.used)에 그 뒤로 지난 시간을 더함. 돌아올 때마다 빈 저장으로 서버와 다시 맞춤. */
(function (w) {
  'use strict';
  var D = w.document, X = null, Q = null;   /* Q = LecOmrD */
  var LS0 = 'lec-omr0';   /* 이 기기에 남기는 것 {열쇠 표시: {과제 id · 'c:' + 과제 id: {못 보낸 답, 걸음, 듣던 자리, at}}} · 나갈 때 class.html 이 지움 */
  var PLAY = '<svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M8 4.6v14.8a.9.9 0 0 0 1.4.75l11-7.4a.9.9 0 0 0 0-1.5l-11-7.4A.9.9 0 0 0 8 4.6z"/></svg>';
  var PAUSE = '<svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><rect x="5.5" y="4" width="4.6" height="16" rx="1.4"/><rect x="13.9" y="4" width="4.6" height="16" rx="1.4"/></svg>';
  /* 꼴 = class.html 의 새 디자인 값(--u-* · --w3-*)과 부품(.shd .backb · .cdx>.shh · .btn-fill · .btn-line)을 그대로 씀. 여기는 이 화면에만 있는 것 */
  var CSS = [
    '.omw{--om-i:var(--u-i1);--om-q:var(--u-i2);--om-g:var(--u-gr);--om-r:#A33A2A;--om-gd:#B08A48;--om-gt:#775513;--om-ln:var(--u-ln);--om-cd:#FDFAF4;--om-tr:#EAE4D6;--om-hp:rgba(210,176,116,.2)}',
    'html.dk .omw{--om-g:#A9D3BB;--om-r:#F2A999;--om-gd:#C9A567;--om-gt:#E3C78F;--om-cd:#1B201D;--om-tr:#0C100E}',
    '.omw{--od-i:var(--om-i);--od-q:var(--om-q);--od-g:var(--om-g);--od-gd:var(--om-gd);--od-r:var(--om-r);--od-bd:var(--om-ln);color:var(--om-i)}',
    '.omw .od{touch-action:manipulation}.omw *,.omw *:before,.omw *:after{box-sizing:border-box}.omw button{font-family:inherit;-webkit-tap-highlight-color:transparent;touch-action:manipulation}.omw p{margin:0}.omw h2{margin:0;font-size:inherit;font-weight:600}',
    '.omw button:focus-visible,.omw [role=button]:focus-visible,.omw [tabindex="-1"]:focus-visible{outline:2px solid var(--om-gd);outline-offset:2px}.omw [tabindex="-1"]:focus{outline:0}',
    '.omw .vh{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}',
    /* 머리 */
    '.omw .omh{flex:none}.omw .omh .rt{justify-self:end;margin-left:auto;font-size:15px;line-height:20px;color:var(--om-q);font-variant-numeric:tabular-nums;white-space:nowrap}.omw .omh .rt b{color:var(--om-i);font-weight:600}',
    '.omw:not(#_) .omh .sht{min-width:0;overflow:hidden;text-overflow:ellipsis;font-size:15px;line-height:20px;font-weight:400;color:var(--om-q)!important}.omw:not(#_) .omh.t{grid-template-columns:auto minmax(0,1fr) auto}',
    '.omw:not(#_) .shh .sec{flex:0 1 auto;min-width:0;overflow:hidden;text-overflow:ellipsis}.omw:not(#_) .shh .sec.lg{font-size:18px}.omw .shh .shm{min-width:0;flex:0 1 auto;overflow:hidden}.omw .shh .shm span{overflow:hidden;text-overflow:ellipsis}',
    /* 단추: 초록 = 할 일 하나 · 상아 = 나머지 */
    '.omw:not(#_) .omp,.omw:not(#_) .oms{display:flex;align-items:center;justify-content:center;min-height:50px;margin:0;padding:6px 16px;border-radius:999px;font-size:17px;line-height:22px;font-weight:600;text-align:center}.omw:not(#_) .omp:active,.omw:not(#_) .oms:active{transform:none}',
    '.omw:not(#_) .sm{flex:none;width:auto;min-height:44px;padding:6px 16px;font-size:15px;white-space:nowrap}.omw button[disabled]{opacity:.55;cursor:default}.omw:not(#_) .omt{width:auto;min-height:44px;margin:16px auto 0;padding:6px 22px;font-size:15px}',
    /* 카드 */
    '.omw .omc{padding:0}.omw .omc+.omc{margin-top:16px}.omw .omc>.in{padding:18px 20px 20px}.omw .omc.vs{overflow:visible}.omw .bt{display:grid;gap:12px;margin-top:20px}.omw .bt:empty{display:none}.omw .cel-lis{height:82px}.omw .cel-lis .celf{left:50%;right:auto;width:128px;margin-left:-64px}',
    /* 시작 전 */
    '.omw .st0 h2{font-size:24px;line-height:32px;letter-spacing:-.02em}.omw .st0 .mt{margin-top:4px;font-size:15px;line-height:22px;color:var(--om-q)}.omw .st0 .ex{margin-top:14px;font-size:17px;line-height:26px}.omw .lt{margin-top:10px;font-size:15px;line-height:22px;color:var(--om-gt)}.omw .er{margin-top:12px;font-size:15px;line-height:22px;color:var(--om-r)}.omw .er:empty,.omw .np:empty{display:none}.omw .np{color:var(--om-i)}',
    /* 푸는 중 */
    '.omw.omg{display:flex;flex-direction:column;height:100vh;height:100svh;min-height:0;padding-top:env(safe-area-inset-top,0px);padding-bottom:0;overflow:hidden}',
    '.omw .omk{position:relative;flex:none;margin:4px 0 8px;padding:9px 16px 12px;border-radius:20px;background:url(class-k3/p-g.webp) 0 0/100% 100% no-repeat #154B34;box-shadow:inset 0 1px 0 rgba(255,255,255,.24),0 1.25px 0 #C2A266,0 3px 5px -1px rgba(60,52,24,.26);color:#FFFBEE}html.dk .omw .omk{box-shadow:inset 0 1px 0 rgba(255,255,255,.16),0 1px 0 rgba(194,162,102,.62),0 3px 5px -1px rgba(0,0,0,.5)}',
    '.omw .omk .r1{display:flex;align-items:center;gap:12px;font-variant-numeric:tabular-nums}.omw .omk .r1>b{font-size:42px;line-height:50px;font-weight:600;letter-spacing:-.02em}.omw .omk .b{margin-left:auto;text-align:right}.omw .omk .b small{display:block;font-size:13px;line-height:17px;color:rgba(255,251,238,.82)}.omw .omk .b b{display:block;font-size:18px;line-height:23px;font-weight:600}.omw .omk.ov .b b{color:#F0DDB2}',
    '.omw:not(#_) .omk .pz{display:flex;align-items:center;justify-content:center;flex:none;width:50px;height:50px;padding:0;border:0;border-radius:50%;background:var(--w3-i);box-shadow:0 0 0 1px #C2A266,0 2px 4px rgba(0,14,8,.4);color:#174730}.omw:not(#_) .omk .pz:active{box-shadow:var(--w3-id)}',
    '.omw .bar{position:relative;height:6px;border-radius:3px;background:var(--om-tr);overflow:hidden}.omw .omk .bar{margin-top:7px;background:rgba(0,22,13,.42);box-shadow:inset 0 1px 1px rgba(0,14,8,.4)}.omw .bar i{position:absolute;left:0;top:0;bottom:0;width:0;border-radius:3px;background:linear-gradient(180deg,#F0DDB2,#D2B074 45%,#B08A48)}.omw .bar i.f2{opacity:.42}',
    '.omw .oma{flex:none;display:flex;align-items:center;gap:12px;margin:0 0 8px}.omw:not(#_) .oma .pl{display:flex;align-items:center;justify-content:center;flex:none;width:44px;height:44px;padding:0;border:0;border-radius:50%;background:var(--u-ky);box-shadow:0 0 0 1px var(--om-gd),var(--u-kys);color:var(--u-gr)}.omw:not(#_) .oma .pl:active{box-shadow:var(--u-kyd)}.omw .oma .tx{flex:1 1 0;min-width:0;font-size:15px;line-height:20px;font-variant-numeric:tabular-nums}.omw .oma .tx small{display:block;font-size:13px;line-height:17px;color:var(--om-q)}',
    '.omw .omb{flex:0 1 auto;min-height:92px;overflow-y:auto;overscroll-behavior:contain;margin:0 0 8px;padding:5px 6px;border-radius:20px;background:var(--u-cd);box-shadow:var(--u-cs);-webkit-overflow-scrolling:touch}.omw .bd{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:2px 4px}',
    '.omw .ce{position:relative;display:flex;align-items:center;justify-content:center;gap:7px;min-width:0;height:44px;margin:0;padding:0 2px;border:0;border-radius:22px;background:none;color:var(--om-i);font-size:15px;line-height:1;font-variant-numeric:tabular-nums}.omw .ce .n{flex:none;min-width:18px;white-space:nowrap;color:var(--om-q);text-align:right}',
    '.omw .ce .v{display:flex;align-items:center;justify-content:center;width:22px;height:30px;border-radius:11px;box-shadow:inset 0 0 0 1px var(--om-ln);font-size:16px;font-weight:600}.omw .omb .ce .v{box-shadow:inset 0 0 0 1px rgba(110,109,99,.62)}html.dk .omw .omb .ce .v{box-shadow:inset 0 0 0 1px rgba(176,172,160,.55)}.omw:not(#_) .omb .ce.on .v{background:var(--om-i);box-shadow:none;color:var(--om-cd)}.omw:not(#_) .omb .ce.on.lt1 .v{box-shadow:0 0 0 2px var(--om-cd),0 0 0 4px var(--om-gd)}',
    '[data-omh] .omw .od,[data-omh] .omw [data-o]:not([data-o=back]):not([data-o=again]):not([data-o=play]):not([data-o=b10]):not([data-o=run]){pointer-events:none}.omw:not(#_) .ce.cu{border-radius:12px;background:var(--w3-i);box-shadow:inset 0 0 0 1.5px var(--om-gd),0 2px 5px -1px rgba(60,50,20,.2)}html.dk .omw:not(#_) .ce.cu{background:rgba(255,255,255,.05)}.omw .ce.cu .n{color:var(--om-i);font-weight:600}.omw .ce.fl:after{content:"";position:absolute;top:4px;right:6px;width:8px;height:8px;border-radius:50%;background:#C9A361}.omw:not(#_) .ce.sk .v{box-shadow:none;color:var(--om-q);font-weight:400}',
    '.omw .omd{position:relative;flex:none;margin:auto -20px 0;padding:11px 20px calc(10px + env(safe-area-inset-bottom,0px));border-radius:26px 26px 0 0;background:var(--u-cd);box-shadow:0 -1px 0 var(--om-ln),0 -6px 18px rgba(60,45,15,.09)}',
    '.omw .omd .l{display:flex;align-items:center;gap:10px;min-height:44px}.omw .omd .l>b{flex:none;font-size:28px;line-height:34px;font-weight:600;letter-spacing:-.02em}.omw .omd .l>span{flex:1 1 0;min-width:0;font-size:14px;line-height:18px;color:var(--om-gt)}',
    '.omw .d5{display:grid;grid-template-columns:repeat(5,56px);justify-content:space-between;margin:8px 0 10px}.omw:not(#_) .d5 button{width:56px;height:56px;margin:0;padding:0;border:0;border-radius:50%;background:var(--u-ky);box-shadow:inset 0 0 0 1.5px var(--om-gd),var(--u-kys);color:var(--u-gr);font-size:23px;font-weight:600;font-variant-numeric:tabular-nums}.omw:not(#_) .d5 button:active{box-shadow:inset 0 0 0 1.5px var(--om-gd),var(--u-kyd)}.omw:not(#_) .d5 button[aria-pressed=true]{background:var(--w3-g);box-shadow:var(--w3-gs);color:#FFFBEE}',
    '.omw:not(#_) .omd #omEn{width:100%;min-height:48px}.omw:not(#_) #omFl[aria-pressed=true]{box-shadow:inset 0 0 0 1.5px var(--om-gd),var(--u-kys)}#omFl:before{content:"";flex:none;width:8px;height:8px;margin-right:8px;border-radius:50%;box-shadow:inset 0 0 0 1.5px var(--om-gd)}#omFl[aria-pressed=true]:before{background:#C9A361;box-shadow:none}',
    '.omw .say{position:absolute;left:20px;right:20px;bottom:100%;margin-bottom:8px;padding:11px 14px;border-radius:14px;background:var(--om-i);color:var(--om-cd);font-size:15px;line-height:21px;text-align:center;pointer-events:none}.omw .say:empty{display:none}',
    '.omw .ask p{padding:6px 0 2px;font-size:20px;line-height:28px;font-weight:600;text-align:center}.omw .ask small{display:block;font-size:15px;line-height:22px;color:var(--om-q);text-align:center}.omw .two{display:grid;grid-template-columns:1fr 1.5fr;gap:10px;margin-top:14px}.omw:not(#_) .two button{padding-left:6px;padding-right:6px}',
    /* 결과: 가장 큰 글자 = 점수 하나 */
    '.omw .rl{font-size:15px;line-height:20px;color:var(--om-q)}.omw .rv{display:flex;align-items:baseline;justify-content:space-between;gap:12px;margin:2px 0 12px;font-variant-numeric:tabular-nums}.omw .rv b{font-size:76px;line-height:78px;font-weight:600;letter-spacing:-.045em}.omw .rv b small{margin-left:6px;font-size:22px;font-weight:600;letter-spacing:0}.omw .rv span{padding-bottom:11px;font-size:22px;line-height:28px;font-weight:600}',
    '.omw .rm{margin-top:14px!important;font-size:17px;line-height:25px}.omw .rm b{font-weight:600}.omw .sl{margin-top:4px!important;font-size:15px;line-height:22px;color:var(--om-q)}.omw .sl b{color:var(--om-i);font-weight:600}.omw .bar+.sl{margin-top:14px!important}.omw .ttl{display:flex;align-items:baseline;justify-content:space-between;margin:0 0 6px;font-size:18px;line-height:26px;font-weight:600}.omw .ttl span{font-size:15px;font-weight:400;color:var(--om-q);font-variant-numeric:tabular-nums}',
    '.omw .orw,.omw .orq{display:flex;align-items:center;gap:10px;width:100%;min-height:52px;margin:0;padding:6px 0;border:0;box-shadow:inset 0 1px 0 var(--om-ln);background:none;color:var(--om-i);font-size:17px;line-height:23px;text-align:left}.omw .orw .a,.omw .orq .a{min-width:46px;font-weight:600;font-variant-numeric:tabular-nums}.omw .orw .b,.omw .orq .b{flex:1 1 0;min-width:0}.omw .orw .c{flex:none;font-size:15px;color:var(--om-q)}.omw .orw .c.g:after{content:" \\2713"}.omw .orw:active{opacity:.6}',
    '.omw .orw:after{content:"";flex:none;width:14px;height:14px;background:var(--om-q);-webkit-mask:var(--u-cr) 50%/contain no-repeat;mask:var(--u-cr) 50%/contain no-repeat}.omw .orw[aria-expanded]:after{-webkit-mask-image:var(--u-cb);mask-image:var(--u-cb)}.omw .orw[aria-expanded=true]:after{transform:rotate(180deg)}.omw .orw.fx:after{content:none}.omw .orw .b small{display:block;font-size:14px;line-height:19px;color:var(--om-q)}.omw .orw.n1{box-shadow:none}',
    '.omw .bd.ro .ce{height:40px}.omw .bd.ro .ce.x .v{box-shadow:inset 0 0 0 1.5px var(--om-r);color:var(--om-r);text-decoration:line-through}.omw .lgd{margin-top:8px!important;font-size:14px;line-height:20px;color:var(--om-q)}',
    /* 모두 맞힌 날(원장님 12-30): 점수판 = 짙은 초록 · 금색 숫자(그림 한 장 class-k3/gd.webp · 못 받으면 글자 그대로) · 내 답이 금색으로 참 */
    '.omw .pfc{position:relative;z-index:1;padding:20px 22px 26px;border-radius:26px;background:radial-gradient(110% 95% at 24% 0,rgba(66,134,101,.34),rgba(66,134,101,0) 62%),linear-gradient(120deg,#1A5A40,#164D36 46%,#123D2A) #154B34;box-shadow:inset 0 1px 0 rgba(255,255,255,.24),0 0 0 1px #C2A266,0 12px 26px -10px rgba(16,44,30,.5);color:#FFFBEE;text-align:center}.omw .pfc .pfn{position:relative;display:flex;align-items:flex-end;justify-content:center;gap:5px;margin:8px 0 2px;font-variant-numeric:tabular-nums}.omw .pfc .pfn small{padding-bottom:12px;font-size:24px;line-height:30px;font-weight:600;color:rgba(255,251,238,.88)}.omw .pfc h1{margin:0;font-size:26px;line-height:34px;font-weight:600;letter-spacing:-.02em;color:#FFFBEE;text-shadow:0 1px 1.5px rgba(0,24,14,.5)}.omw .pfc .rl,.omw .pfc .sl{color:rgba(255,251,238,.84)}.omw .pfc .sl{margin-top:6px!important;line-height:20px}.omw .pfc .bt{max-width:320px;margin-left:auto;margin-right:auto}',
    '.omw .dg{display:flex;font-size:118px;font-weight:600;letter-spacing:0;filter:drop-shadow(0 2px 1px rgba(0,22,13,.42)) drop-shadow(0 9px 12px rgba(0,22,13,.34))}@media(max-width:371px){.omw .dg{font-size:104px}}.omw .dg i{display:block;height:.984em;margin:0 -.022em;font-style:normal;line-height:.984em;text-align:center;color:#EBCF93}.omw .dg.im i{-webkit-text-fill-color:transparent;background:url(class-k3/gd.webp) 0 0/8.7em .984em no-repeat}.omw .dg i.j0{width:.639em;background-position:-.24em 0}.omw .dg i.j1{width:.459em;background-position:-1.119em 0}.omw .dg i.j2{width:.603em;background-position:-1.818em 0}.omw .dg i.j3{width:.632em;background-position:-2.661em 0}.omw .dg i.j4{width:.646em;background-position:-3.533em 0}.omw .dg i.j5{width:.617em;background-position:-4.419em 0}.omw .dg i.j6{width:.633em;background-position:-5.276em 0}.omw .dg i.j7{width:.567em;background-position:-6.149em 0}.omw .dg i.j8{width:.631em;background-position:-6.956em 0}.omw .dg i.j9{width:.633em;background-position:-7.827em 0}',
    '.omw .bd.gd .ce{height:42px}.omw .bd.gd .ce:not(.sk) .v{width:24px;height:32px;border-radius:12px;background:linear-gradient(168deg,#F8ECCB,#E2C68D 42%,#C29A52 92%) 50% 100%/100% 100% no-repeat;box-shadow:inset 0 1px 0 rgba(255,252,240,.95),inset 0 -1px 1.5px rgba(116,80,22,.42),0 1px 2.5px rgba(92,66,20,.38);color:#2A2110}.omw .bd.gd .ce.fl:after{content:none}.omw .bd.gd .ce.fl .v{background:none;box-shadow:inset 0 0 0 1.5px #C9A361;color:var(--om-i)}',
    '@media(prefers-reduced-motion:no-preference){.omw .bd.wv .ce:not(.sk) .v{animation:omwv .46s cubic-bezier(.22,1,.36,1) both}}@keyframes omwv{from{background-size:100% 0;box-shadow:inset 0 0 0 1px var(--om-ln),inset 0 0 0 rgba(116,80,22,0),0 0 0 rgba(92,66,20,0);color:var(--om-i)}}',
    /* 오답 한 문항 */
    '.omw .stp{display:flex;gap:6px;margin:0 0 14px;padding:0;list-style:none}.omw .stp li{flex:1 1 0;min-width:0;padding-top:7px;border-top:3px solid var(--om-tr);font-size:14px;line-height:19px;color:var(--om-q);white-space:nowrap}.omw .stp li.dn{border-color:#C9A361}.omw .stp li.on{border-color:#C9A361;color:var(--om-i);font-weight:600}',
    '.omw .tx1{margin:0 0 12px!important;font-size:17px;line-height:25px;font-weight:600}.omw .ntc{margin:-6px 0 12px!important;font-size:15px;line-height:22px;color:var(--om-q)}.omw .od [role=button]{cursor:pointer;border-radius:4px;-webkit-tap-highlight-color:rgba(176,138,72,.2)}.omw .od .od-s.no,.omw .od .od-w.no{text-decoration:underline;text-decoration-color:var(--om-r);text-decoration-thickness:2px;text-underline-offset:.24em}.omw .od .od-w[role=button]{padding:3px 1px}',
    '.omw .od .od-b[role=button],.omw .od .od-b.yes,.omw .od .od-b.no{padding:10px 12px;border-radius:14px;box-shadow:inset 0 0 0 1px var(--om-ln)}.omw .od .od-b.no{box-shadow:inset 0 0 0 1.5px var(--om-r)}.omw .od .od-b.yes{box-shadow:inset 0 0 0 2px var(--om-g)}.omw .od .od-m[role=button]{padding:4px 0}.omw .od .od-m.on u{text-decoration-color:var(--om-g)}.omw .od .od-m.no u{text-decoration-color:var(--om-r)}',
    '@media(hover:hover){.omw .od [role=button]:hover{background:var(--om-hp)}}',
    '.omw .why{margin-top:12px!important;padding-left:12px;border-left:3px solid #C9A361;font-size:16px;line-height:25px}.omw .vl{margin:14px 0 0;padding:0;list-style:none;font-size:16px;line-height:24px}.omw .vl li{display:flex;gap:10px;padding:7px 0;border-top:1px solid var(--om-ln)}.omw .vl b{font-weight:600;min-width:104px;overflow-wrap:anywhere}.omw .vl span{flex:1 1 0;min-width:0}.omw .vl em{flex:none;font-style:normal;font-size:14px;color:var(--om-gt)}',
    '.omw .qs{margin:18px 0 10px!important;font-size:17px;line-height:25px;font-weight:600}.omw .ol{display:grid;gap:9px}.omw .omo{display:flex;align-items:flex-start;gap:9px;width:100%;min-height:50px;margin:0;padding:12px 16px;border:0;border-radius:20px;background:var(--u-ky);box-shadow:var(--u-kys);color:var(--om-i);font-size:16px;line-height:25px;text-align:left}html.dk .omw .omo{box-shadow:inset 0 0 0 1px var(--om-ln)}.omw .omo:active{box-shadow:var(--u-kyd)}.omw .omo .n{flex:none;font-family:"Apple SD Gothic Neo","Malgun Gothic",sans-serif}.omw .omo .t{flex:1 1 0;min-width:0;overflow-wrap:anywhere}.omw .omo em{flex:none;font-style:normal;font-size:14px;color:var(--om-gt)}',
    '.omw .omo[aria-pressed=true],.omw .omo.ok{box-shadow:inset 0 0 0 2px var(--om-g)}html.dk .omw .omo[aria-pressed=true],html.dk .omw .omo.ok{box-shadow:inset 0 0 0 2px var(--om-g)}.omw .omo.ok em{color:var(--om-g);font-weight:600}.omw .omo.no em{color:var(--om-r)}.omw .omo[disabled]{opacity:1}.omw:not(#_) .ol div.omo{min-height:0;padding:5px 0;background:none;box-shadow:none}.omw:not(#_) .ol div.omo.ok,.omw:not(#_) .ol div.omo.no{padding:9px 13px;border-radius:16px;box-shadow:inset 0 0 0 2px var(--om-g)}.omw:not(#_) .ol div.omo.no{box-shadow:inset 0 0 0 1.5px var(--om-r)}',
    '.omw .o5{display:grid;grid-template-columns:repeat(5,56px);justify-content:space-between}.omw:not(#_) .o5 .omo{flex-direction:column;align-items:center;justify-content:flex-start;gap:3px;width:56px;min-height:56px;padding:2px 0 0;border-radius:12px;background:none;box-shadow:none;text-align:center}.omw .o5 .omo .n{display:flex;align-items:center;justify-content:center;width:52px;height:52px;border-radius:50%;background:var(--u-ky);box-shadow:inset 0 0 0 1.5px var(--om-gd),var(--u-kys);color:var(--u-gr);font-family:inherit;font-size:21px;line-height:1;font-weight:600}.omw .o5 .omo:active .n{box-shadow:inset 0 0 0 1.5px var(--om-gd),var(--u-kyd)}.omw:not(#_) .o5 .omo[aria-pressed=true] .n{background:var(--w3-g);box-shadow:var(--w3-gs);color:#FFFBEE}.omw .o5 .omo.ok .n{box-shadow:inset 0 0 0 2.5px var(--om-g)}.omw .o5 .omo.no .n{box-shadow:inset 0 0 0 2px var(--om-r);color:var(--om-r)}.omw .o5 .omo em{font-size:12px;line-height:15px;white-space:nowrap}',
    '.omw .lb{display:block;font-size:14px;line-height:19px;color:var(--om-q)}.omw .vp{margin-top:12px!important;font-size:16px;line-height:25px}.omw .vp b,.omw .nt2 b{font-weight:600}.omw .omo.was{background:none;box-shadow:inset 0 0 0 1px var(--om-ln)}html.dk .omw .omo.was{box-shadow:inset 0 0 0 1px var(--om-ln)}.omw .omo.was .t,.omw .omo.was .n{color:var(--om-q)}',
    '.omw .od .od-s[role=button],.omw .od .od-w[role=button]{text-decoration:underline;text-decoration-color:var(--om-g);text-decoration-thickness:1px;text-underline-offset:.24em}',
    '.omw .od .od-s.me{max-width:none;overflow:visible;font-size:inherit;color:inherit;white-space:inherit;text-overflow:clip}',   /* 앱에 먼저 있던 .me(이름 한 줄)가 걸리는 것을 되돌림 */
    '.omw .ft{position:sticky;bottom:0;z-index:3;margin:0;padding:14px 20px calc(16px + env(safe-area-inset-bottom,0px));background:var(--u-cd);box-shadow:0 -1px 0 var(--om-ln),0 -6px 18px rgba(60,45,15,.08);border-radius:26px 26px 28px 28px}.omw .ft p{font-size:16px;line-height:24px}.omw .ft p+p{margin-top:4px}.omw .ft p.h{font-size:17px;line-height:25px;font-weight:600}.omw .ft p.ok{color:var(--om-g)}.omw .ft p.no{color:var(--om-r)}.omw:not(#_) .ft .omp,.omw:not(#_) .ft .oms{margin-top:12px}.omw .ft .ol{margin-top:10px}.omw .ft .wd{font-size:22px;line-height:30px;font-weight:600}.omw .ft.mt0{padding:0;box-shadow:none;background:none}',
    '.omw .ft .nt2{font-size:15px;line-height:22px;color:var(--om-q)}.omw .ft .gw{display:flex;gap:10px;align-items:baseline;font-size:17px;line-height:25px}.omw .ft .gw b{font-weight:600}.omw .ft .pk{display:flex;align-items:center;gap:12px;margin-top:4px}.omw .ft .pk p{flex:1 1 0;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-size:15px;color:var(--om-q)}.omw:not(#_) .ft .pk button{margin:0}',
    '.omw .vq{margin-top:10px}.omw .vw{display:flex;align-items:center;justify-content:space-between;gap:12px;margin-bottom:6px}.omw .vw b{min-width:0;font-size:17px;line-height:25px;font-weight:600;overflow-wrap:anywhere}.omw:not(#_) .ft .vw button{margin:0}.omw .v3{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px}.omw:not(#_) .v3 .omo{align-items:center;justify-content:center;min-height:48px;padding:7px 6px;border-radius:16px;font-size:16px;line-height:21px;text-align:center}.omw .ft .oms[aria-pressed=true]{box-shadow:inset 0 0 0 2px var(--om-g)}.omw .ft .wy{margin-top:6px}.omw .ft .wy .lb{display:inline-block;margin-right:9px}.omw .ft .wy b{font-weight:600}',
    '@media(max-height:620px){.omw .ft.lg{position:static}}.omw .lq{display:block;width:100%;height:auto;margin:12px 0 0;border-radius:14px;background:#FFF}',
    /* 근거 쓰기: 고른 문장 = 옅은 바탕 + 밑줄 · 쓴 뒤에 보기 답 */
    '.omw .ytx{display:block;width:100%;height:50px;margin:10px 0 0;padding:0 14px;border:1px solid #CDBF9C;border-radius:12px;background:var(--w3-f);box-shadow:var(--w3-fs);color:var(--om-i);font:inherit;font-size:17px;-webkit-appearance:none;appearance:none}.omw .ytx::placeholder{color:var(--om-q);opacity:1}.omw .ytx:focus{outline:0;border-color:#154931;box-shadow:var(--w3-ff)}html.dk .omw .ytx{border-color:#4A514C;background:#121613;box-shadow:none}html.dk .omw .ytx:focus{border-color:#C9A567;box-shadow:0 0 0 1px #C9A567}',
    '.omw:not(#_) .ft .two button{margin:0}.omw .gx{margin:0;font-size:17px;line-height:25px;overflow-wrap:anywhere}.omw .gx dt{font-size:14px;line-height:19px;color:var(--om-q)}.omw .gx dd{margin:0}.omw .gx dd+dt{margin-top:9px}.omw .gx .b{font-weight:600}.omw .gy{font-size:16px;line-height:24px}.omw .gx+.gy{margin-top:12px;padding-top:10px;border-top:1px solid var(--om-ln)}.omw .gy p.gq{font-size:14px;line-height:19px;color:var(--om-q)}.omw .gx i,.omw .gy i{display:block;font:400 16px/23px "Times New Roman",Georgia,serif;color:var(--om-q)}.omw .gy p+p{margin-top:8px}.omw .gy p.gq+p{margin-top:3px}.omw .od+.gb,.omw .why+.gb{margin-top:14px;padding-top:12px;border-top:1px solid var(--om-ln)}',
    /* 확인 시험 · 목록 */
    '.omw .dots{display:flex;gap:5px;margin:0 0 16px}.omw .dots i{flex:1 1 0;height:4px;border-radius:2px;background:var(--om-tr)}.omw .dots i.f{background:#C9A361}.omw .nv{display:grid;grid-template-columns:1fr 1.5fr;gap:10px}.omw:not(#_) .nv button{margin-top:0}.omw .vq{padding:14px 0;border-top:1px solid var(--om-ln)}.omw .vq:first-of-type{border-top:0;padding-top:0}.omw .vq h3{margin:0 0 8px;font-size:20px;line-height:28px;font-weight:600}.omw .exb{padding:4px 0 18px}',
    /* 넓은 화면 · 낮은 화면 */
    '@media(min-width:700px){.omw .bd{grid-template-columns:repeat(9,minmax(0,1fr));gap:6px}.omw .omb{padding:12px}.omw .omc>.in{padding:24px 28px 26px}.omw .ft{padding-left:28px;padding-right:28px}.omw .omd{margin:auto 0 16px;border-radius:26px;box-shadow:var(--u-cs)}.omw .bt.c{max-width:360px;margin-left:auto;margin-right:auto}.omw .ft .two,.omw .nv{max-width:480px;margin-left:auto;margin-right:auto}.omw:not(#_) .ft>div>.omp,.omw:not(#_) .ft>div>.oms{max-width:480px;margin-left:auto;margin-right:auto}}',
    '@media(max-width:699px) and (max-height:835px){.omw .omb .bd{grid-template-columns:repeat(6,minmax(0,1fr));column-gap:1px}.omw .omb .ce{gap:5px}}@media(min-width:372px) and (max-width:699px) and (max-height:770px){.omw .omb .bd{grid-template-columns:repeat(7,minmax(0,1fr))}.omw .omb .ce{gap:3px}.omw .omb .ce .n{min-width:15px;font-size:13px}.omw .omb .ce .v{width:20px;border-radius:10px}}',
    '@media(max-width:345px){.omw .o5{grid-template-columns:repeat(5,48px)}.omw:not(#_) .o5 .omo{width:48px}.omw .o5 .omo .n{width:46px;height:46px}}',
    '@media(max-width:371px){.omw .omb{padding:5px 3px}.omw .omb .bd{grid-template-columns:repeat(6,minmax(0,1fr));column-gap:1px}.omw .omb .ce{gap:3px}.omw .omb .ce .n{min-width:15px;font-size:13px}.omw .omb .ce .v{width:20px;border-radius:10px}.omw .omk .r1>b{font-size:34px}.omw .stp{gap:4px}.omw .stp li{font-size:13px;letter-spacing:-.04em}.omw .rv b{font-size:64px;line-height:68px}.omw .bd.ro{column-gap:0}.omw .bd.ro .ce{gap:5px}}@media(max-width:345px){.omw .omb .ce{gap:2px;padding:0}}',
    '@media(max-height:500px) and (min-width:560px){.omw.omg{display:grid;grid-template-columns:minmax(0,1fr) 316px;grid-template-rows:auto auto auto minmax(0,1fr);column-gap:16px;max-width:none}.omw.omg .omh,.omw.omg .omk,.omw.omg .oma,.omw.omg .omb{grid-column:1}.omw.omg .omb{grid-row:4;min-height:0;margin-bottom:12px}.omw.omg .omd{grid-column:2;grid-row:1/5;align-self:center;margin:0;padding-left:16px;padding-right:16px;border-radius:26px;box-shadow:var(--u-cs);padding-bottom:12px}.omw.omg .bd{grid-template-columns:repeat(7,minmax(0,1fr));gap:2px}.omw .say{bottom:auto;top:100%;margin-top:8px}}',
    '@media(prefers-reduced-motion:no-preference){.omw .omk .bar i{transition:width .3s linear}}',
    /* 종이 없는 시험의 한 문항 · 스스로 풀기 목록의 해 */
    '.omw .qg{display:flex;align-items:center;gap:12px;margin:0 0 16px;font-size:14px;line-height:18px;color:var(--om-q);font-variant-numeric:tabular-nums}.omw .qg .bar{flex:1 1 0;height:4px}.omw .qg b{color:var(--om-i);font-weight:600}.omw .omc.t0 .od,.omw .omc.t0 .od-ko,.omw .omc.t0 .lsn{margin-bottom:16px}.omw .omc.t0 .tx1{margin-bottom:14px!important}',
    '.omw .lsn .er{margin-top:8px}.omw:not(#_) .lsn button{width:100%;gap:10px}.omw .lsn button svg{flex:none}.omw .ft #omW{display:block;margin-bottom:8px;font-size:14px;line-height:19px;color:var(--om-gt);text-align:center}.omw .ft #omW:empty{display:none}.omw .scp{margin-top:18px;padding-top:12px;border-top:1px solid var(--om-ln)}.omw .scp .lb{margin-bottom:6px}',
    '.omw .yh{margin:16px 0 2px;font-size:15px;line-height:20px;font-weight:600}.omw .yh:first-child{margin-top:6px}.omw .lrt{padding:14px 0 10px}.omw .lrt p{font-size:15px;line-height:22px}.omw:not(#_) .lrt .oms{margin-top:10px}'
  ].join('\n');
  function css() {
    var s;
    if (D.getElementById('omCss')) return;
    s = D.createElement('style'); s.id = 'omCss'; s.textContent = Q.css + '\n' + CSS;
    D.head.appendChild(s);
  }

  /* ------------------------------------------------------------ 작은 것 */
  function $(id) { return D.getElementById(id); }
  function isArr(a) { return Object.prototype.toString.call(a) === '[object Array]'; }
  function own(o, k) { return !!o && Object.prototype.hasOwnProperty.call(o, k); }
  function keys(o) { return o ? Object.keys(o) : []; }
  function esc(s) { return Q.esc(s); }
  function p2(n) { return (n < 10 ? '0' : '') + n; }
  function hs(s) { var h = 5381, i; s = String(s); for (i = 0; i < s.length; i += 1) h = ((h * 33) ^ s.charCodeAt(i)) >>> 0; return h; }
  function day(s) { var m = /^\d{4}-(\d\d)-(\d\d)/.exec(String(s || '')); return m ? +m[1] + '월 ' + +m[2] + '일' : ''; }
  function still() { try { return w.matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (e) { return false; } }
  function top0() { try { w.scrollTo(0, 0); } catch (e) { /* 없음 */ } }
  function glide(y) { try { w.scrollTo({ top: Math.max(0, y), behavior: still() ? 'auto' : 'smooth' }); } catch (e) { w.scrollTo(0, Math.max(0, y)); } }
  function focus(id) { var e = $(id); if (e) { try { e.focus({ preventScroll: true }); } catch (x) { /* 없음 */ } } }
  function mix(seed, a) {   /* 뜻 셋의 차례: 같은 것은 늘 같은 차례 */
    var b = a.slice(), i, j, h = hs(seed), t;
    for (i = b.length - 1; i > 0; i -= 1) { j = h % (i + 1); h = Math.floor(h / (i + 1)) + 7 * i; t = b[i]; b[i] = b[j]; b[j] = t; }
    return b;
  }
  function why(r) { return r && (r.err || r.why) || ''; }

  /* ------------------------------------------------------------ 이 기기에 남기기 */
  function sid(me) { return (me.k === 'chk' ? 'c:' : '') + me.id; }
  function lget() { var a = X.o.api.lsGet(LS0, null), m = a && a[hs(X.o.key).toString(36)]; m = m && m[sid(X)]; return m && typeof m === 'object' ? m : null; }
  function lput() {
    var me = X, a = me.o.api.lsGet(LS0, null), h = hs(me.o.key).toString(36), m, k, j, n, old, r = { at: Date.now(), fa: me.fa }, any = false;
    if (!a || typeof a !== 'object' || isArr(a)) a = {};
    m = a[h] && typeof a[h] === 'object' ? a[h] : (a[h] = {});
    for (k in me.dt) if (own(me.dt, k)) { r.d = r.d || {}; r.d[k] = me.dt[k].v; any = true; }
    if (me.k === 'omr') {
      if (keys(me.st).length) { r.st = me.st; any = true; }
      if (me.s < 2 && me.t > 1) { r.t = Math.floor(me.t); any = true; }
      if (own(me.dt, 'run')) r.u = Math.floor(secs());
      if (me.s === 1 && isT() && me.cur != null) { r.i = me.cur; any = true; }   /* 풀던 문항 */
    } else if (me.pa) { r.pa = 1; any = true; }
    if (any) m[sid(me)] = r; else delete m[sid(me)];
    n = 0; old = '';
    for (k in m) if (own(m, k)) { n += 1; if (!old || (+m[k].at || 0) < (+m[old].at || 0)) old = k; }
    if (n > 8) delete m[old];
    for (k in a) {   /* 옛 열쇠의 것(2주) = 지움 */
      if (!own(a, k) || k === h) continue;
      n = 0;
      for (j in a[k]) if (own(a[k], j)) n = Math.max(n, +(a[k][j] || {}).at || 0);
      if (Date.now() - n > 1209600000) delete a[k];
    }
    me.o.api.lsSet(LS0, a);
  }

  /* 이 기기에 남은 것 = 같은 풀이의 것만(선생님이 다시 풀게 했으면 버림) · z.old = 서버의 마지막 저장보다 먼저 남긴 것(다른 기기에서 이어 풂) → 빈 칸만 채움 */
  function kept(r, m) {
    var l = lget(), z = { d: {}, st: null, t: 0, u: -1, at: 0, pa: 0, i: -1, old: false };
    if (!l || (X.k === 'chk' ? l.fa !== X.fa : Math.abs((+l.fa || 0) - X.fa) > 10)) return z;
    z.d = l.d || {}; z.st = l.st || null; z.t = +l.t || 0; z.pa = l.pa; z.at = +l.at || 0;
    if (l.u != null) z.u = +l.u || 0;
    if (l.i != null) z.i = +l.i || 0;
    z.old = !!(r.now && m.la && z.at - (Date.now() - r.now * 1000) < m.la * 1000 - 3000);
    return z;
  }

  /* ------------------------------------------------------------ 저장
     dt = 아직 서버에 못 보낸 것 {'p12': {v 값, t 표}} · p 답 a 누른 때 f 헷갈림 l 제한 시간 안의 답 v 어휘 · x 다시 고르기 y 어법 두 걸음 · 'run' 'pz' */
  function put(k, v) { X.dt[k] = { v: v, t: X.tk += 1 }; }
  var NM = { p: 'pick', a: 'at', f: 'flag', l: 'lp', v: 'vp', x: 'fix', y: 'stp' };
  function body(me) {
    var b = {}, k, c, n;
    for (k in me.dt) if (own(me.dt, k)) {
      if (k === 'run' || k === 'pz') { b[k] = me.dt[k].v; continue; }
      c = NM[k.charAt(0)]; n = k.slice(1);
      if (!b[c]) b[c] = {};
      b[c][n] = me.dt[k].v;
    }
    if (own(b, 'run')) b.used = Math.floor(secs());   /* 끊긴 채 멈춰 둔 시간을 서버가 빼게 */
    return b;
  }
  function call(me, b, keep) {
    var a = me.o.api;
    return (me.k === 'chk' ? a.omrChkSave : a.omrSave)(me.o.key, me.id, b, keep ? { keepalive: true } : undefined);
  }
  function dirty(ms) {
    lput();
    if (X.tm) clearTimeout(X.tm);
    X.tm = setTimeout(function () { if (X) { X.tm = 0; save(false); } }, ms == null ? 1200 : ms);
  }
  function clean(me, t) { var k; for (k in me.dt) if (own(me.dt, k) && me.dt[k].t <= t) delete me.dt[k]; }
  function save(keep, sync) {
    var me = X, t, b, n, s0, f0;
    if (!me || !me.r || me.busy || me.bad || (me.k === 'omr' && !me.s)) return;
    if (!keys(me.dt).length && !sync) return;
    if (me.fl && !keep) { me.again = true; return; }
    if (me.tm) { clearTimeout(me.tm); me.tm = 0; }
    t = me.tk; b = body(me); me.fl += 1; n = me.sq += 1; s0 = me.s; f0 = me.fa;
    tell();
    call(me, b, keep).then(function (r) {
      var e = why(r), l;
      me.fl -= 1;
      if (r && r.ok) {
        clean(me, t);
        if (X !== me) { off1(me); return; }
        me.net = false;
        if (me.busy) { lput(); return; }
        l = me.k === 'omr' && r.me ? +r.me.s : -1;
        if (l >= 0 && me.s === s0 && me.fa === f0 && (s0 < 2 ? l !== 1 : l < 2)) { anew(l); return; }   /* 벌써 채점함 · 선생님이 다시 풀게 함 */
        if (l === 1 && n === me.sq && !me.dt.run) base(r.me);
        if (r.fx || r.res) merge(r, n);
        if (me.v === 'f' && (own(b.fix, me.f) && !own(me.r.fx, me.f) || own(b.stp, me.f) && !own(r.fx, me.f))) { anew(l); return; }   /* 그사이 정답이 고쳐져 틀린 문항이 아니게 됨 */
        lput(); nt();
        if (me.again) { me.again = false; save(false); }
        return;
      }
      if (X !== me) return;
      if (e === 'key' || e === 'consent') { me.o.on.gone(r); return; }
      if (e === 'none' || e === 'preview') { me.bad = true; me.net = false; nt(); return; }   /* 숨긴 과제 · 선생님의 «보기만» = 더 저장하지 않음 */
      me.net = true; me.again = false; nt();
      if (me.v === 'f') sent();
      if (keys(me.dt).length) dirty(15000);
    });
  }
  function anew(l) {   /* 이 화면이 모르는 사이에 바뀜 = 서버의 것으로 다시 그림 · nw 1 방금 고친 답은 안 들어감 2 처음부터 다시 */
    if (X.sub) { X.sub = ''; X.o.swap(baseH()); }
    if (l < 1) X.nw = 2; else if (X.s < 2) X.pk = X.pick.slice();
    lput(); load();
  }
  function off1(me) {   /* 화면을 닫은 뒤에 저장이 끝남 = 못 보낸 표시를 지움 */
    var a = me.o.api.lsGet(LS0, null), h = hs(me.o.key).toString(36), m = a && a[h], r = m && m[sid(me)], k;
    if (!r || !r.d) return;
    for (k in r.d) if (own(r.d, k) && !own(me.dt, k)) delete r.d[k];
    if (!keys(r.d).length) delete r.d;
    me.o.api.lsSet(LS0, a);
  }
  /* 첫 화면의 한 줄이 바로 바뀌게(lec_more 와 같은 칸) */
  function tell() {
    if (!X || !X.r) return;
    if (X.k === 'chk') { X.o.on.chk(X.id, X.r.res ? 2 : cnt(X.cp) + cnt(X.vp) ? 1 : 0); return; }
    if (X.k !== 'omr') return;
    X.o.on.omr(X.id, X.s >= 2 && X.r.res ? { s: X.r.res.left.length ? 2 : 3, p: cnt(X.pick), ok: X.r.res.ok, left: X.r.res.left.length } : { s: X.s, p: cnt(X.pick) }, X.r);
  }
  function cnt(a) { var n = 0, i; for (i = 0; i < a.length; i += 1) if (a[i] > 0) n += 1; return n; }

  /* ------------------------------------------------------------ 시계 */
  function base(m) {
    X.used = Math.max(0, +m.used || 0); X.run = m.run ? 1 : 0; X.t0 = Date.now(); X.tp = pf(); X.ck = 0;
    clk();
  }
  function pf() { return w.performance && w.performance.now ? w.performance.now() : Date.now(); }
  function held() { return pf() < (X.nt || 0); }
  var HN = 0;   /* 막기 표시(data-omh)는 앱 바탕 하나에 다니 번호도 하나로 셈: 창마다 세면 닫은 창의 타이머가 새 창의 표시를 지움 */
  function hold(ms) {   /* 새 화면이 그려진 뒤 ms 동안은 누름을 받지 않음: 느린 폰은 그리는 사이에 누른 것이 다 그린 뒤에 와서, 같은 자리에 새로 온 것이 눌림 */
    var x = X, k = HN += 1, e = x.o.app;
    function open() { if (HN === k) { x.nt = 0; e.removeAttribute('data-omh'); } }
    function go() { if (HN === k) { x.nt = pf() + ms; setTimeout(open, ms); } }
    x.nt = pf() + 2000; e.setAttribute('data-omh', ''); setTimeout(open, 2000 + ms);
    if (w.requestAnimationFrame) w.requestAnimationFrame(function () { setTimeout(go, 0); }); else go();
  }
  function secs() { return Math.min(14400, X.used + (X.run ? Math.max(0, (Date.now() - X.t0) / 1000) : 0)); }
  function lim() { return X.clk ? +X.r.lim || (+X.r.mins || 0) * 60 : 0; }
  function tick() {
    var a, b;
    if (!X || X.v !== 'go' || !X.clk || !X.run) return;
    a = Date.now() - X.t0; b = pf() - X.tp;
    if (Math.abs(a - b) > 4000) {   /* 기기 시계가 바뀌었거나 잠들었다 깸 = 서버 시각으로 다시 맞춤 */
      if (a < b) { X.used += b / 1000; X.t0 = Date.now(); }
      X.tp = pf() - (Date.now() - X.t0);
      X.ck = pf();
      save(false, true);
    }
    over(true);
    clk();
  }
  function over(live) {   /* 제한 시간이 막 지남 = 그때의 답을 lp 로 */
    var i, l = lim(), v;
    if (!l || X.lpd || X.s !== 1 || secs() < l || (X.ck && pf() - X.ck < 10000)) return;   /* ck = 시계가 어긋나 서버 시각을 기다리는 중(10초까지) */
    X.lpd = true;
    for (i = 0; i < X.n; i += 1) {
      if (X.sk[i]) continue;
      v = X.at[i] > l ? 0 : X.pick[i];
      X.lp[i] = v; put('l' + X.nos[i], v);
    }
    dirty(300);
    say(Math.round(l / 60) + '분이 지났어요. 계속 풀어도 됩니다.', live ? 8000 : 6000);
    cells();
  }
  function clk() {
    var e = $('omT'), l, s, o, p;
    if (!e || !X.clk) return;
    s = Math.floor(secs()); l = lim();
    if (e.firstChild && e.firstChild.nodeValue === Q.clock(s) && X.cl1 === X.run) return;
    if (X.cl1 !== X.run && (p = $('omP'))) { p.innerHTML = runIn(); p.setAttribute('data-on', String(X.run)); wake(); }   /* 다른 기기에서 멈춰도 단추가 맞게 */
    X.cl1 = X.run;
    e.textContent = Q.clock(s);
    o = l && s >= l;
    $('omK').className = 'omk' + (o ? ' ov' : '');
    if (l) { $('omLa').textContent = o ? '넘긴 시간' : '남은 시간'; $('omL').textContent = o ? '+' + Q.clock(s - l) : Q.clock(l - s); }
    $('omU').style.width = l ? Math.min(100, s * 100 / l).toFixed(2) + '%' : '0';
  }
  function runIn() { return (X.run ? PAUSE : PLAY) + '<span class="vh">' + (X.run ? '멈춤' : '이어서') + '</span>'; }
  function toggle() {
    if (!X.clk) return;
    if (X.run) { X.used = secs(); X.run = 0; X.pz += 1; put('pz', X.pz); }
    else { X.run = 1; }
    X.t0 = Date.now(); X.tp = pf();
    put('run', X.run);
    dirty(0);
    clk(); wake();
  }

  /* 화면이 저절로 꺼지지 않게: 시계가 가거나 소리가 나는 동안 */
  function need() { return !!X && ((X.v === 'go' && X.clk && X.run) || playing()); }
  function wake() {
    var me = X, n = w.navigator;
    if (!me) return;
    if (!need()) { if (me.wl) { try { me.wl.release(); } catch (e) { /* 없음 */ } me.wl = null; } return; }
    if (me.wl || me.wq || !n.wakeLock || !n.wakeLock.request || D.visibilityState !== 'visible') return;
    try {
      me.wq = true;
      n.wakeLock.request('screen').then(function (l) {
        me.wq = false;
        if (X !== me || !need()) { l.release(); return; }
        me.wl = l; l.addEventListener('release', function () { if (me.wl === l) me.wl = null; });
      }, function () { me.wq = false; });
    } catch (e2) { me.wq = false; }
  }

  /* ------------------------------------------------------------ 소리(듣기 보관함의 같은 회차) */
  var AG = '한 번 더 눌러 주세요.';
  function pth(k, no) { return X.r.aud.id + '/' + (k === 'a' ? 'a.m4a' : k + p2(no) + '.webp'); }
  function hasA(no) { var a = X.r && X.r.aud; return !!(a && isArr(a.at) && no >= 1 && no <= a.at.length); }
  function endOf(no) { var a = X.r.aud, i; if (isArr(a.end) && a.end[no - 1] > a.at[no - 1]) return a.end[no - 1]; for (i = no; i < a.at.length; i += 1) if (a.at[i] > a.at[no - 1]) return a.at[i]; return +a.dur || 0; }
  function nowQ(t) { var a = X.r.aud.at, i, k = 0; for (i = 0; i < a.length; i += 1) if (a[i] <= t + 0.05 && (!k || a[i] > a[k - 1])) k = i + 1; return k; }
  function hasP(no) { var q = X.r.aud && X.r.aud.q; if (!isArr(q) || !q.length) return false; return q.every(function (x) { return typeof x === 'number'; }) ? q.indexOf(no) >= 0 : !!q[no - 1]; }
  function xOf(no) { var x = X.r.aud && X.r.aud.x; x = isArr(x) && x[no - 1]; return isArr(x) ? x : null; }   /* 듣기 해설 그림 [폭, 높이] · 다시 고른 뒤에만 옴 */
  function url(p) {
    var me = X;
    if (me.url[p]) return w.Promise.resolve(me.url[p]);
    return me.o.api.fileUrls('lec-aud', [p], me.o.key).then(function (m) { if (m && m[p]) me.url[p] = m[p]; return m && m[p] || ''; }, function () { return ''; });
  }
  function playing() { return !!(X && X.au && !X.au.paused && !X.au.ended && !X.au.error); }
  function au() {
    var a = X.au, me = X;
    if (a) return a;
    a = X.au = new w.Audio(); a.preload = 'metadata';
    function on(ev, fn) { a.addEventListener(ev, function () { if (X === me && me.au === a) fn(); }); }
    on('loadedmetadata', function () { if (me.want != null) { try { a.currentTime = me.want; } catch (e) { /* 없음 */ } me.want = null; } });
    on('timeupdate', function () { if (me.want != null || a.seeking || (me.v === 'q' && a.paused)) return; if (me.stop && isT() && a.currentTime < me.s0 - 1) { a.currentTime = me.s0; return; } me.t = a.currentTime; if (me.stop && me.t >= me.stop) { me.stop = 0; a.pause(); } else if (me.stop && isT() && me.stop - me.t < .4) cutAt(a, me.stop - me.t); pA(); });
    on('playing', function () { me.ae = 0; pA(); wake(); });
    on('pause', function () { pA(); wake(); lput(); });
    on('ended', function () { pA(); wake(); });
    on('error', function () {   /* 주소가 오래됨(6시간) · 끊김 → 한 번 다시 받아 그 자리에서 */
      if (!a.getAttribute('src')) return;
      delete me.url[pth('a')];
      if (me.ae) { me.am = '소리를 불러오지 못했어요.'; pA(); return; }
      me.ae = 1; play(me.t, me.stop);
    });
    return a;
  }
  function cutAt(a, s) {   /* 종이 없는 시험: 문항의 끝에서 바로 멈춤(뒤는 소리 없는 자리) */
    var me = X, z = X.stop, g = X.gn;
    setTimeout(function () { if (X === me && me.gn === g && me.stop === z && playing()) { me.t = z; me.stop = 0; a.pause(); pA(); } }, Math.max(0, s * 1000));
  }
  function play(t, stop) {
    var a = au(), me = X, p = pth('a');
    X.am = ''; X.stop = stop || 0; X.go = X.gn = (X.gn || 0) + 1;
    if (t != null) X.t = t;
    function run() {
      var q;
      if (X !== me || !me.go) return;
      if (a.readyState >= 1) { me.want = null; if (Math.abs(a.currentTime - me.t) > 0.3) { try { a.currentTime = me.t; } catch (e) { me.want = me.t; } } } else me.want = me.t;
      q = a.play();
      if (q && q.then) q.then(null, function (e) { if (X === me && e && e.name === 'NotAllowedError') me.am = AG; pA(); });
      if (me.o.sess) me.o.sess();
      media(); pA();
    }
    if (me.url[p]) { if (a.getAttribute('src') !== me.url[p]) a.src = me.url[p]; run(); return; }   /* 아이폰은 누름과 떨어진 재생을 막음 */
    url(p).then(function (u) {
      if (X !== me) return;
      if (!u) { me.am = '소리를 불러오지 못했어요.'; pA(); return; }
      a.src = u; run();
    });
  }
  function pause() { if (X && X.au) { X.go = 0; try { X.au.pause(); } catch (e) { /* 없음 */ } } }
  function media() {
    var s = w.navigator.mediaSession, me = X;
    if (!s) return;
    try {
      if (w.MediaMetadata) s.metadata = new w.MediaMetadata({ title: X.r.title + ' 듣기', artist: '히즈클래스' });
      s.setActionHandler('play', function () { if (X === me) press(); });
      s.setActionHandler('pause', function () { if (X === me) pause(); });
    } catch (e) { /* 없음 */ }
  }
  function mediaOff() { var s = w.navigator.mediaSession; if (!s) return; try { s.metadata = null; s.setActionHandler('play', null); s.setActionHandler('pause', null); } catch (e) { /* 없음 */ } }
  function press() {
    var no;
    if (playing()) { pause(); return; }
    if (isT() && X.v !== 'q' && X.v !== 'f') return;   /* 잠금 화면 · 이어폰의 «재생»: 종이 없는 시험은 문항을 연 동안만 */
    if (X.v === 'f' || X.v === 'q') { no = X.v === 'q' ? X.nos[X.cur] : X.f; if (!hasA(no)) return; X.hd = 0; X.s0 = X.r.aud.at[no - 1]; play(X.t > X.r.aud.at[no - 1] && X.t < endOf(no) - 1 ? null : X.r.aud.at[no - 1], endOf(no)); return; }
    play(X.t >= X.r.aud.dur - 1 ? 0 : null);
  }
  function pA() {   /* 소리 줄 */
    var b = $('omAp'), t = $('omAt'), on = playing(), no;
    if (!b) return;
    if (X.v === 'q') {   /* 듣기 단추 하나 */
      no = X.nos[X.cur]; if (X.t >= endOf(no) - 1) X.hd = no;   /* press() 의 «처음부터»와 같은 자리 */
      no = on ? '멈춤' : X.am ? '다시 받기' : X.hd === no ? '다시 듣기' : X.t > X.r.aud.at[no - 1] + .5 ? '이어 듣기' : '듣기';
      if (X.am === AG) no = '듣기';
      if (b.getAttribute('data-t') !== no) { b.setAttribute('data-t', no); b.setAttribute('data-on', String(on)); b.innerHTML = (on ? PAUSE : PLAY) + '<span>' + no + '</span>'; }
      if (t.textContent !== X.am) t.textContent = X.am || '';
      return;
    }
    if (b.getAttribute('data-on') !== String(on)) { b.setAttribute('data-on', String(on)); b.innerHTML = on ? PAUSE : PLAY; b.setAttribute('aria-label', on ? '듣기 멈춤' : X.v === 'f' ? '다시 듣기' : '듣기 재생'); }
    if (X.am) { t.textContent = X.am; t.removeAttribute('data-t'); return; }
    if (X.v === 'f') { t.textContent = '다시 듣기'; return; }
    no = nowQ(X.t);
    on = '듣기' + (no && X.t > 0 ? ' ' + no + '번' : '') + '|' + Q.clock(X.t) + ' / ' + Q.clock(X.r.aud.dur);
    if (t.getAttribute('data-t') !== on) { t.setAttribute('data-t', on); t.innerHTML = esc(on.split('|')[0]) + '<small>' + on.split('|')[1] + '</small>'; }
  }
  function audHTML(b10) { return '<div class="oma"><button class="pl" type="button" id="omAp" data-o="play" aria-label="듣기 재생">' + PLAY + '</button><div class="tx" id="omAt"></div>' + (b10 ? bt(0, 'b10', '10초 뒤로', '', 'sm') : '') + '</div>'; }

  function lsnHTML() { return '<div class="lsn">' + bt(0, 'play', PLAY + '<span>듣기</span>', 'id="omAp"') + '<p class="er" id="omAt" role="status"></p></div>'; }   /* 종이 없는 시험의 듣기 */

  /* ------------------------------------------------------------ 틀 */
  function draw(h, c) { X.o.app.innerHTML = '<div class="wrap omw' + (c ? ' ' + c : '') + '">' + h + '</div>'; ev(X.o.app); if (X.o.drawn) X.o.drawn(); }
  function ev(e) { if (Q && Q.even) Q.even(e); }   /* 영어 지문 = 양쪽 정렬 · 낱말 사이가 고르게(자리를 재기 전에) */
  function bt(p, o, t, x, c) { return '<button class="' + (p ? 'btn-fill omp' : 'btn-line oms') + (c ? ' ' + c : '') + '" type="button" data-o="' + o + '"' + (x ? ' ' + x : '') + '>' + t + '</button>'; }   /* p = 할 일 하나(초록) · 아니면 상아 */
  function head(b, t, r, s) {   /* 뒤로 단추 · 가운데 작은 이름(푸는 중) · 오른쪽 · s = 아래에 띠 제목이 따로 있음(이름은 제목이 아님) */
    return '<div class="shd omh' + (t ? ' t' : '') + '"><button class="backb" type="button" data-o="back"><span class="ar" aria-hidden="true">‹</span>' + b + '</button>' + (t ? (s ? '<span class="sht">' : '<h1 class="sht" id="omH" tabindex="-1">') + esc(t) + (s ? '</span>' : '</h1>') : '') + '<span class="rt">' + (r || '') + '</span></div>';
  }
  function band(t, r) { return '<div class="shh"><h1 class="sec' + (String(t).length > 15 ? ' lg' : '') + '" id="omH" tabindex="-1">' + esc(t) + '</h1>' + (r ? '<span class="shm"><span>' + esc(r) + '</span></span>' : '') + '</div>'; }   /* 카드의 초록 띠 */
  function sec(h, c, id) { return '<section class="cdx omc' + (c ? ' ' + c : '') + '"' + (id ? ' id="' + id + '"' : '') + '>' + h + '</section>'; }
  function info(m, re) {
    X.v = 'info';
    draw(head('목록') + sec(band(X.o.title || 'OMR 채점') + '<div class="in"><p style="font-size:17px;line-height:26px">' + esc(m) + '</p><div class="bt c">' + (re ? bt(1, 'again', '다시 해 보기') : bt(1, 'back', '뒤로')) + '</div></div>'));
  }
  /* 없는 과제: 스스로 풀려던 시험이 그사이 과제로 나갔으면 그 과제로 이어 감(한 번만 새로 받음) · 아니면 볼 수 없음 */
  function gone1(me) {
    function no() { if (X === me) info('지금은 볼 수 없는 과제예요.', false); }
    if (me.k === 'omr' && me.o.moved) me.o.moved(me.r && me.r.title, no); else no();
  }
  var ST;
  function say(t, ms) { var e = $('omS'); if (!e) return; e.textContent = t; if (ST) clearTimeout(ST); ST = setTimeout(function () { var x = $('omS'); if (x) x.textContent = ''; }, ms || 4000); }

  /* ------------------------------------------------------------ 받기 */
  function load() {
    var me = X, a = X.o.api;
    pause();
    X.v = 'load'; X.sub = X.sub || '';
    draw(head('목록') + '<div class="sload"></div>');
    if (X.k === 'list') { lst(); return; }
    (X.k === 'chk' ? a.omrChk : a.omrOpen)(X.o.key, X.id).then(function (r) {
      if (X !== me) return;
      if (!r || !r.ok) {
        if (me.o.on.gone(r)) return;
        if (why(r) === 'none') gone1(me); else info(me.o.net(), true);
        return;
      }
      if (me.k === 'chk') takeC(r); else take(r);
    });
  }
  function nums(a, n, d) { var b = [], i, v; for (i = 0; i < n; i += 1) { v = isArr(a) && a[i] != null ? +a[i] : d; b.push(v === v ? v : d); } return b; }
  function take(r) {
    var m = r.me || {}, i, l, d, k, no, pk, c;
    X.r = r; X.fa = +m.fa || 0; X.nos = r.nos || []; X.n = X.nos.length; X.ix = {}; X.sk = [];
    for (i = 0; i < X.n; i += 1) { X.ix[X.nos[i]] = i; X.sk.push(!!(r.sk && r.sk.indexOf(X.nos[i]) >= 0)); }
    X.pick = nums(m.pick, X.n, 0); X.flag = nums(m.flag, X.n, 0); X.at = nums(m.at, X.n, -1); X.lp = nums(m.lp, X.n, -1);
    X.s = +m.s || 0; X.clk = !!m.clk; X.pz = +m.pz || 0; X.dt = {}; X.st = {}; X.bad = false; X.net = false; X.cl1 = null;
    X.lpd = X.lp.some(function (v) { return v >= 0; });
    r.fx = r.fx || {}; r.q = r.q || {};
    X.tn = X.tn || {}; for (k in r.q) if (own(r.q, k) && r.q[k] && r.q[k].tn) X.tn[k] = r.q[k].tn;   /* 시험에 적힌 유형 이름(채점 뒤에는 틀린 번호의 것만 옴) */
    if (r.res) { r.res.left = r.res.left || []; r.res.bad = r.res.bad || []; }
    X.used = 0; X.run = 0; base(m);
    l = kept(r, m); d = l.d;
    if (X.s === 1) {
      pk = X.pick.slice();
      for (k in d) if (own(d, k)) {
        no = k.slice(1); i = X.ix[no];
        if (l.old && (!/^[pa]\d/.test(k) || pk[i] > 0)) continue;
        if (k === 'run') { X.used = l.u < 0 ? secs() : Math.min(14400, l.u + (d.run ? Math.max(0, Date.now() - l.at) / 1000 : 0)); X.t0 = Date.now(); X.tp = pf(); X.run = d.run ? 1 : 0; put('run', X.run); continue; }
        if (k === 'pz') { X.pz = Math.max(X.pz, +d.pz || 0); put('pz', X.pz); continue; }
        if (i == null || !/^[pafl]/.test(k)) continue;
        X[{ p: 'pick', a: 'at', f: 'flag', l: 'lp' }[k.charAt(0)]][i] = +d[k] || 0; put(k, +d[k] || 0);
        if (k.charAt(0) === 'l') X.lpd = true;
      }
      if (l.t > 1 && !isT()) X.t = l.t;
      if (X.cur == null && isT() && l.i >= 0 && l.i < X.n && !l.old) X.cur = l.i;
    } else if (X.s >= 2) {
      for (k in d) if (own(d, k)) {
        no = k.slice(1);
        if (k.charAt(0) === 'x' && !r.fx[no] && r.res && r.res.left.indexOf(+no) >= 0) put(k, d[k]);
        if (k.charAt(0) === 'y') { c = r.fx[no]; if (c ? c.nx ? (d[k].g != null) === !!c.w : gram(no) && !c.v : own(X.dt, 'x' + no)) put(k, d[k]); }
      }
      if (l.st) for (k in l.st) if (own(l.st, k) && l.st[k] && l.st[k].l && r.res && (r.res.left.indexOf(+k) >= 0 || mid(k))) X.st[k] = l.st[k];
    }
    if (X.o.cel && (X.s < 2 || X.r.res && X.r.res.left.length)) X.o.cel.pre('lis');   /* 곧 채점하거나 고칠 문항이 남음 = 장면 그림을 미리 받음 */
    if (X.pk && X.s >= 2 && X.pk.some(function (v, j) { return v > 0 && v !== X.pick[j]; })) X.nw = 1;
    if (X.nw === 2) X.cur = null;   /* 새 풀이 = 1번부터 */
    X.pk = null;
    if (X.s >= 2) { lput(); X.sub = ''; X.v = 'res'; drawRes(); } else if (X.s === 1) go1(); else { lput(); drawStart(); }
    X.nw = 0;
    if (keys(X.dt).length) dirty(400);
    tell();
  }
  function rk(f) { return !f ? 0 : f.nx ? f.m != null ? 2 : 1 : f.v ? 4 : 3; }   /* 그 문항을 어디까지 풀었나 */
  function merge(r, n) {   /* n = 몇 번째로 보낸 것의 답인가 · 먼저 보낸 것의 답이 나중에 오면(다른 앱에 다녀와 두 번 보냄) 되돌아가지 않게 */
    var k, c, me = X, now = false, i, all;
    if (r.res && (n >= (X.mq || 0) || !X.r.res)) { r.res.left = r.res.left || []; r.res.bad = r.res.bad || []; X.r.res = r.res; X.mq = n; }
    if (r.me && r.me.s) X.s = +r.me.s;
    if (r.chk !== undefined) X.r.chk = r.chk;
    for (k in r.q || {}) if (own(r.q, k)) { c = X.r.q[k]; if (c && r.q[k]) { for (i in r.q[k]) if (own(r.q[k], i)) c[i] = r.q[k][i]; } }
    if (r.x && X.r.aud) { if (!isArr(X.r.aud.x)) X.r.aud.x = []; for (k in r.x) if (own(r.x, k)) X.r.aud.x[+k - 1] = r.x[k]; }
    for (k in r.fx || {}) if (own(r.fx, k) && rk(r.fx[k]) >= rk(X.r.fx[k])) {
      X.r.fx[k] = r.fx[k];
      if (done(k)) delete X.st[k];
      if (String(X.f) === k) now = true;
    }
    tell();
    if (X.r.res && !X.r.res.left.length && X.r.res.bad.length && !X.ce) {
      all = X.r.res.bad.every(function (n) { return X.r.fx[n] && X.r.fx[n].r; });
      if (all) cel('re');
    }
    if (me.v === 'f' && now && nxt(X.f) && !(card(X.f) && card(X.f).kv)) { lput(); load(); return; }   /* 전에 받아 둔 옛 지문 자료 = 새것으로 다시 받음 */
    if (me.v === 'f' && now) {
      hold(350); fDraw(true);
      if (!done(X.f) || !gram(X.f) && card(X.f)) focus('omI'); else glideF();
    } else if (me.v === 'res') { drawRes(); celGo(); }
  }
  function cel(why2) { var c = X.o.cel; if (c && c.ok('lis') && c.once(X.id, why2)) { X.ce = 'lis'; X.cg = true; } }
  function celGo() { if (X.cg) { X.cg = false; X.o.cel.run(X.ce, 0, allOk(X.r.res) ? 500 : 0); } }   /* 500 = 마지막 번호가 금색으로 찰 때 전구가 켜짐 */

  /* ------------------------------------------------------------ 시작 전 */
  function isT() { return !!X && X.k === 'omr' && !!X.r && X.r.kd === 'test'; }   /* 종이 없는 시험 = 문제가 화면에 나옴 */
  function go1() { if (isT()) drawQ(); else drawGo(); }
  function how() {   /* 시작 화면의 안내 */
    var r = X.r;
    if (isT()) return '문제가 여기에 나와요. 그만두었다가 이어서 풀 수 있어요.';
    return (X.o.self && X.o.self() ? '시험지를 준비하고 시작해 주세요.' : '종이에 풀면서 답을 바로 눌러 주세요.') + (r.mins ? ' 시작을 누르면 시계가 갑니다.' : '') + (r.aud ? ' 듣기도 여기서 나옵니다.' : '');
  }
  function noPp() { return !isT() && X.o.self && X.o.self() ? '시험지가 없으면 선생님께 받으세요.' : ''; }
  function meta() { var r = X.r, a = [isT() ? X.n + '문항' : r.no + '번']; if (r.mins) a.push(r.mins + '분'); if (r.due) a.push(day(r.due) + '까지'); return a.join(' · '); }
  function drawStart() {
    var r = X.r, h, me = X;
    X.v = 'start';
    if (X.o.self && !isT()) X.o.self(function () { var e = X === me && X.v === 'start' && $('omHw'); if (e) { e.textContent = how(); $('omNp').textContent = noPp(); } });   /* 목록을 이제 받음(주소로 바로 들어옴) */
    h = band('OMR 채점') + '<div class="in st0"><h2>' + esc(r.title) + '</h2><p class="mt">' + esc(meta()) + '</p>' +
      '<p class="ex" id="omHw">' + how() + '</p><p class="lt np" id="omNp">' + noPp() + '</p>' +
      (r.late ? '<p class="lt">마감이 지났어요. 지금 내면 «늦게 냄»으로 적혀요.</p>' : '') +
      (X.nw === 2 ? '<p class="lt">선생님이 다시 풀게 하셨어요. 처음부터 풀어 주세요.</p>' : '') +
      '<p class="er" id="omE" role="alert"></p><div class="bt c">' + bt(1, 's1', '시작') + (r.mins ? bt(0, 's0', '이미 다 풀었어요') : '') + '</div></div>';
    draw(head('목록') + sec(h));
  }
  function start(c) {
    var me = X, b;
    if (X.busy) return;
    X.busy = true; X.o.hold(1); $('omE').textContent = '';
    b = X.o.app.querySelectorAll('.st0 button'); b[0].disabled = true; if (b[1]) b[1].disabled = true;
    call(me, { start: 1, clk: c }).then(function (r) {
      me.o.hold(-1); me.busy = false;
      if (X !== me) return;
      if (r && r.ok) {
        X.s = 1; X.clk = !!c; X.fa = +r.now || 0;
        if (r.me && +r.me.s >= 1 && (me.sf || +r.me.s > 1 || !!r.me.run !== !!c || +r.me.used > 5)) { load(); return; }   /* 다른 기기에서 벌써 시작함 */
        base(r.me || { used: 0, run: c }); tell(); go1(); hold(350); top0(); return;
      }
      if (me.o.on.gone(r)) return;
      if (why(r) === 'none') { gone1(me); return; }
      b[0].disabled = false; if (b[1]) b[1].disabled = false; me.sf = 1;   /* 답만 끊겼고 시작은 됐을 수 있음 → 다음에는 서버의 것으로 엶 */
      $('omE').textContent = '연결이 끊겼어요. 잠시 뒤 다시 눌러 주세요.';
    });
  }

  /* ------------------------------------------------------------ 번호판(푸는 중 · 확인 시험을 종이로 풀었을 때) */
  function isC() { return X.k === 'chk'; }
  function lab(i) { return isC() ? i + 1 : X.nos[i]; }
  function arr() { return isC() ? X.cp : X.pick; }
  function skp(i) { return !isC() && X.sk[i]; }
  function cellIn(i) {
    var v = arr()[i];
    return '<span class="n">' + lab(i) + '</span><span class="v">' + (skp(i) ? '–' : v || '') + '</span>';
  }
  function cellCl(i) {
    var l = !isC() && lim();
    return 'ce' + (skp(i) ? ' sk' : arr()[i] ? ' on' : '') + (i === X.cur ? ' cu' : '') + (!isC() && X.flag[i] ? ' fl' : '') + (l && X.at[i] > l && arr()[i] ? ' lt1' : '');
  }
  function cellLa(i) { var v = arr()[i]; return lab(i) + '번, ' + (skp(i) ? '채점하지 않음' : v ? v + '번 고름' : '비어 있음') + (!isC() && X.flag[i] ? ', 헷갈림' : ''); }
  function board() {
    var h = '', i;
    for (i = 0; i < arr().length; i += 1) h += '<button class="' + cellCl(i) + '" type="button" id="omC' + i + '" data-o="n' + i + '"' + (skp(i) ? ' disabled style="opacity:1"' : '') + (i === X.cur ? ' aria-current="true"' : '') + ' aria-label="' + cellLa(i) + '">' + cellIn(i) + '</button>';
    return '<div class="omb" id="omB"><div class="bd">' + h + '</div></div>';
  }
  function pc(i) {
    var e = $('omC' + i);
    if (!e) return;
    e.className = cellCl(i); e.innerHTML = cellIn(i); e.setAttribute('aria-label', cellLa(i));
    if (i === X.cur) e.setAttribute('aria-current', 'true'); else e.removeAttribute('aria-current');
  }
  function cells() { var i; for (i = 0; i < arr().length; i += 1) pc(i); }
  function holes() { var n = 0, i, a = arr(); for (i = 0; i < a.length; i += 1) if (!skp(i) && !a[i]) n += 1; return n; }
  function padHTML() {
    var h = '<div class="l"><b id="omN"></b><span id="omW" role="status"></span>' + (isC() ? '' : bt(0, 'fl', '헷갈림', 'id="omFl"', 'sm')) + '</div><div class="d5">', i;
    for (i = 1; i <= 5; i += 1) h += '<button type="button" data-o="d' + i + '" id="omD' + i + '">' + i + '</button>';
    return h + '</div>' + bt(0, 'end', '', 'id="omEn"');
  }
  function fl1() { if ($('omFl')) $('omFl').setAttribute('aria-pressed', String(!!X.flag[X.cur])); }
  function pad() {
    var i, v = arr()[X.cur], a = arr(), n = 0, t = 0, e;
    if (!$('omN')) return;
    $('omN').textContent = lab(X.cur) + '번';
    for (i = 1; i <= 5; i += 1) { $('omD' + i).setAttribute('aria-pressed', String(v === i)); $('omD' + i).setAttribute('aria-label', lab(X.cur) + '번 답 ' + i); }
    fl1();
    for (i = 0; i < a.length; i += 1) if (!skp(i)) { t += 1; if (a[i]) n += 1; }
    X.cn = [n, t]; nt();
    e = $('omEn'); e.className = holes() ? 'btn-line oms' : 'btn-fill omp'; e.textContent = isC() && X.r.vo.length ? '다음 · 어휘' : '채점하기';
  }
  function nt() {   /* 고른 수 = 머리 오른쪽 · 저장이 밀렸을 때의 한 줄 = 번호 옆 */
    var e = $('omM'), n = $('omW'), t = X.net ? '연결되면 저장돼요' : X.bad ? '지금은 닫힌 과제예요' : '';
    if (e && X.cn) e.innerHTML = '<b>' + X.cn[0] + '</b> / ' + X.cn[1];
    if (n && n.textContent !== t) n.textContent = t;
    if (X.v === 'f') sent();
  }
  function see() {   /* 지금 번호가 번호판 안에 보이게(번호판만 움직임) */
    var b = $('omB'), e = $('omC' + X.cur), r, s;
    if (!b || !e) return;
    r = e.getBoundingClientRect(); s = b.getBoundingClientRect();
    if (r.top < s.top + 4) b.scrollTop -= s.top + 52 - r.top; else if (r.bottom > s.bottom - 4) b.scrollTop += r.bottom - s.bottom + 52;
  }
  function drawGo() {
    var r = X.r, h, l = lim(), i;
    X.v = 'go'; X.ask = false;
    if (X.cur == null) { for (i = 0; i < X.n && (X.sk[i] || X.pick[i]); i += 1) { /* 첫 빈 문항 */ } X.cur = i < X.n ? i : 0; while (X.sk[X.cur] && X.cur < X.n - 1) X.cur += 1; }
    h = head('그만', r.title, '<span id="omM"></span>');
    if (X.clk) h += '<div class="omk" id="omK"><div class="r1"><button class="pz" type="button" data-o="run" id="omP" data-on="' + X.run + '">' + runIn() + '</button><b id="omT" role="timer" aria-label="지난 시간"></b>' + (l ? '<span class="b"><small id="omLa"></small><b id="omL"></b></span>' : '') + '</div>' +
      '<div class="bar" aria-hidden="true"' + (l ? '' : ' hidden') + '><i id="omU"></i></div></div>';
    if (r.aud) h += audHTML(true);
    h += board() + '<div class="omd" id="omDk"><div class="say" id="omS" role="status"></div><div id="omQ">' + padHTML() + '</div></div>';
    draw(h, 'omg');
    pad(); clk(); if (r.aud) { pA(); url(pth('a')); }
    see(); over(false); wake();
  }
  function go2(i) { var o = X.cur; X.cur = i; if (o !== i) pc(o); pc(i); pad(); see(); }
  function nextI(i) { var j; for (j = i + 1; j < arr().length; j += 1) if (!skp(j)) return j; return i; }
  function digit(v) {   /* 고른 번호를 다시 누르면 지우고 그 문항에 머묾 */
    var i = X.cur, t = Date.now(), no;
    if (X.ask || X.busy || skp(i)) return;
    if (X.ld === v && t - X.lt < (X.li === i ? 700 : 150)) return;   /* 손가락이 튀어 두 번 눌린 것만 버림(같은 답이 이어질 때 빨리 눌러도 다 들어감 · 다음으로 안 넘어가는 마지막 문항은 더 넉넉히) */
    X.ld = v; X.lt = t; X.li = i;
    if (arr()[i] === v) v = 0;
    if (isC()) { X.cp[i] = v; put('p' + i, v); dirty(); }
    else {
      over(true);
      no = X.nos[i]; X.pick[i] = v; X.at[i] = X.clk && X.run ? Math.floor(secs()) : -1;
      put('p' + no, v); put('a' + no, X.at[i]); dirty();
    }
    if (X.v === 'q') { qPick(); return; }   /* 저절로 넘어가지 않음 */
    go2(v ? nextI(i) : i);
  }
  function flag() { var i = X.cur; X.flag[i] = X.flag[i] ? 0 : 1; put('f' + X.nos[i], X.flag[i]); dirty(); if (X.v === 'q') { fl1(); return; } pc(i); pad(); }

  /* ------------------------------------------------------------ 종이 없는 시험: 한 쪽에 한 문항 · 답안지 */
  function step(d) { var j; for (j = X.cur + d; j >= 0 && j < X.n; j += d) if (!X.sk[j]) return j; return -1; }
  function drawQ(f) {   /* f = 쪽을 넘김 */
    var i, no, c, t, h, at = 0, all1 = 0;
    pause(); X.t = 0; X.am = ''; X.hd = 0; X.v = 'q'; X.ask = false;
    if (X.cur == null || X.cur >= X.n) { for (i = 0; i < X.n && (X.sk[i] || X.pick[i]); i += 1) { /* 첫 빈 문항 */ } X.cur = i < X.n ? i : 0; }
    if (X.sk[X.cur]) { i = step(1); X.cur = i < 0 ? X.cur : i; }
    for (i = 0; i < X.n; i += 1) if (!X.sk[i]) { all1 += 1; if (i <= X.cur) at += 1; }
    no = X.nos[X.cur]; c = card(no); t = ty(no);
    h = '<div class="qg"><div class="bar" aria-hidden="true"><i style="width:' + pc1(at, all1) + '"></i></div><span><b>' + at + '</b> / ' + all1 + '</span></div>' +
      '<p class="tx1">' + esc(c && c.st || '알맞은 답을 고르세요.') + '</p>' + (Q.g(t) === 'l' && hasA(no) ? lsnHTML() : '') + (c ? Q.pass(c, { ty: t }) : '') + qOpt(c);
    i = step(1) < 0;
    draw(head('그만', X.r.title, bt(0, 'qb', '답안지', '', 'sm'), 1) + sec(band(no + '번', nm(no)) + '<div class="in">' + h + bt(0, 'fl', '헷갈림', 'id="omFl"', 'omt') + '</div><div class="ft"><span id="omW" role="status"></span><div id="omQ">' +
      '<div class="nv"' + (step(-1) < 0 ? ' style="grid-template-columns:1fr"' : '') + '>' + (step(-1) < 0 ? '' : bt(0, 'cb', '이전')) + bt(1, i ? 'qb' : 'cf', '다음') + '</div></div></div>', 'vs t0'));
    fl1(); nt(); lput();
    if ($('omAp')) { pA(); url(pth('a')); }
    if (f) { top0(); focus('omH'); }
    wake();
  }
  function qOpt(c) {
    var op = Q.opts(c), h = '', i, v = X.pick[X.cur];
    for (i = 1; i <= 5; i += 1) h += '<button class="omo" type="button" data-o="d' + i + '" aria-pressed="' + (v === i) + '"' + (op ? '' : ' aria-label="' + i + '번"') + '>' + (op ? '<span class="n">' + Q.N[i - 1] + '</span><span class="t"' + (/[a-z]{3}/i.test(op[i - 1]) ? ' lang="en"' : '') + '>' + op[i - 1] + '</span>' : '<span class="n">' + i + '</span>') + '</button>';
    return '<div class="' + (op ? 'ol' : 'o5') + '" id="omO">' + h + '</div>';
  }
  function qPick() { var a = $('omO').children, i; for (i = 0; i < a.length; i += 1) a[i].setAttribute('aria-pressed', String(X.pick[X.cur] === i + 1)); }
  function qGo(d) { var i = step(d); if (i < 0) return; hold(300); X.cur = i; drawQ(true); }
  function sheet() {   /* 답안지 = 번호판 · 번호를 누르면 그 문항으로 */
    var i, n = 0, a = 0;
    if (X.v !== 'q') return;
    pause(); hold(300);
    if (!X.sub) { X.sub = 'b'; X.o.push(baseH() + '~b'); }
    X.v = 'qb'; X.ask = false;
    for (i = 0; i < X.n; i += 1) if (!X.sk[i]) { a += 1; if (X.pick[i]) n += 1; }
    X.cn = [n, a];
    draw(head('문제', '답안지', '<span id="omM"></span>') + board() + '<div class="omd" id="omDk"><div class="say" id="omS" role="status"></div><div id="omQ">' + shEnd() + '</div></div>', 'omg');
    nt(); see(); focus('omH');
  }
  function shEnd() { return '<div class="l"><span id="omW" role="status"></span></div>' + bt(!holes(), 'end', '채점하기', 'id="omEn"'); }
  function qAt(i) { X.cur = i; X.sub = ''; hold(300); drawQ(true); X.o.pop(baseH()); }

  /* 채점은 한 번뿐 = 누르면 먼저 물음 */
  function ask() {
    var n, h, q;
    if (isC() && X.v === 'pap' && X.r.vo.length) { X.i = X.it.length; drawC(); top0(); return; }
    n = holes(); if (isC()) n += X.vp.length - cnt(X.vp);
    X.ask = true; if (!isC()) gold();
    h = '<div class="ask"><p id="omH2" tabindex="-1">' + (n ? '비운 문항이 ' + n + '개 있어요.' : '채점할까요?') + '</p><small id="omE" role="status">채점하면 답을 바꿀 수 없어요.</small><div class="two">' + bt(0, 'endn', '더 풀기') + bt(1, 'endy', '채점하기', 'id="omY"') + '</div></div>';
    q = $('omQ'); q.innerHTML = h; hold(350); focus('omH2');   /* «채점하기»를 두 번 눌러도 확인 없이 채점되지 않음 */
  }
  function noAsk() { X.ask = false; hold(350); if (X.v === 'go' || X.v === 'pap') { $('omQ').innerHTML = padHTML(); pad(); } else if (X.v === 'qb') { $('omQ').innerHTML = shEnd(); nt(); } else $('omQ').innerHTML = navC(); }
  function all() {   /* 화면에 보이는 답을 모두 함께 보냄(앞 저장이 늦게 닿아도 보이는 대로 채점되게) */
    arr().forEach(function (v, i) { var k = 'p' + (isC() ? i : X.nos[i]); if (v > 0 && !skp(i) && !own(X.dt, k)) put(k, v); });
    if (isC()) X.vp.forEach(function (v, i) { if (v > 0 && !own(X.dt, 'v' + i)) put('v' + i, v); });
  }
  function end() {
    var me = X, b;
    if (X.busy) return;
    if (!isC()) over(false);
    all();
    X.busy = true; X.o.hold(1); if (X.tm) { clearTimeout(X.tm); X.tm = 0; }
    $('omY').disabled = true; $('omY').textContent = '채점하는 중';
    b = body(me); b.end = 1;
    call(me, b).then(function (r) {
      me.o.hold(-1); me.busy = false;
      if (X !== me) return;
      if (r && r.ok) {
        me.dt = {}; me.ask = false; pause(); wake(); lput();
        if (me.sub === 'b') { me.sub = ''; me.o.pop(baseH()); }   /* 답안지에서 채점함 = 쌓은 한 겹을 거둠 */
        if (isC()) { if (!r.res) { load(); return; } takeC(r); top0(); return; }
        if (!r.res) { load(); return; }
        if (allOk(r.res)) { cel('all'); X.wv = 1; }   /* 채점한 그 순간에만: 장면 · 내 답이 차례로 참 */
        me.pk = me.pick.slice(); take(r); top0(); celGo(); return;
      }
      if (me.o.on.gone(r)) return;
      if (why(r) === 'none') { info('지금은 볼 수 없는 과제예요.', false); return; }
      if (why(r) === 'start') { anew(0); return; }   /* 그사이 선생님이 다시 풀게 함 */
      lput();
      if ($('omY')) { $('omY').disabled = false; $('omY').textContent = '채점하기'; $('omE').textContent = '연결이 끊겼어요. 답은 남아 있으니 다시 눌러 주세요.'; }
    });
  }

  /* ------------------------------------------------------------ 결과 */
  function nm(no) { return isT() && X.tn && X.tn[no] || Q.nm(X.r.ty[X.ix[no]]); }
  var GD = null;   /* 금색 숫자 그림 {ok: 받음} · 채점하기를 누를 때 미리 받음 · 늦게 오면 글자 숫자를 보이다 바꿈 */
  function gold() {
    if (GD) return;
    GD = new Image();
    GD.onload = function () { var e = $('omR'); GD.ok = 1; e = e && e.querySelector('.dg'); if (e) e.className = 'dg im'; };
    GD.onerror = function () { GD = null; };
    GD.src = 'class-k3/gd.webp';
  }
  function allOk(s) { return s.n > 0 && s.ok === s.n && (s.lok == null || s.lok === s.n); }   /* 제한 시간 안에 모두 맞힘 */
  function drawRes() {
    var r = X.r, s = r.res, h, a = [], i, no, f, c = r.chk, two = s.lok != null, l = lim(), left = s.left.filter(function (x) { return !pend(x); }).length, t, g = [], pt, p1, p2, dot = false, pf = allOk(s), wv = pf && X.wv, hg = '';
    X.v = 'res'; X.wv = 0;
    /* 주인공 = 제한 시간 안의 점수 하나(점수가 없는 과제 = 맞은 수) */
    pt = s.pt != null; p1 = pt ? (two && s.lpt != null ? s.lpt : s.pt) : two ? s.lok : s.ok; p2 = pt ? s.pt : s.ok;
    if (pf) {
      gold();
      h = '<p class="rl">' + esc(r.title) + '</p><p class="pfn"><span class="vh">' + (pt ? p1 + '점' : s.n + '문항 중 ' + s.ok + '문항 맞음') + '</span><b class="dg' + (GD && GD.ok ? ' im' : '') + '" aria-hidden="true">' + String(p1).replace(/\d/g, '<i class="j$&">$&</i>') + '</b><small aria-hidden="true">' + (pt ? '점' : '/ ' + s.n) + '</small></p><h1 id="omH" tabindex="-1">모두 맞았어요</h1>';
      if (pt) a.push(Q.grade(p1) + '등급');
    } else h = band(r.title) + '<div class="in">' + (two || !pt ? '<p class="rl">' + (two ? Math.round(l / 60) + '분 안에' : '맞은 문항') + '</p>' : '') +
      '<div class="rv"><b>' + p1 + '<small>' + (pt ? '점' : '/ ' + s.n) + '</small></b>' + (pt ? '<span>' + Q.grade(p1) + '등급</span>' : '') + '</div>' +
      '<div class="bar" aria-hidden="true">' + (p2 > p1 ? '<i class="f2" style="width:' + pc1(p2, pt ? 100 : s.n) + '"></i>' : '') + '<i style="width:' + pc1(p1, pt ? 100 : s.n) + '"></i></div>';
    if (two && s.ok > s.lok) h += '<p class="rm">' + (pt ? '끝까지 푼 점수' : '끝까지 맞은 수') + ' <b>' + (pt ? s.pt + '점 · ' + Q.grade(s.pt) + '등급' : s.ok + ' / ' + s.n) + '</b></p><p class="sl">시간이 모자라 놓친 문항 ' + (s.ok - s.lok) + '개</p>';
    if (X.clk && s.used > 0 && s.used < 14400) a.push(Q.mins(s.used) + '분 걸렸어요');
    if (s.late) a.push('늦게 냄');
    if (a.length) h += '<p class="sl">' + a.join(' · ') + '</p>';
    if (X.nw === 1) h += '<p class="sl">벌써 채점이 끝나서, 방금 고친 답은 들어가지 않았어요.</p>';
    if (!s.bad.length) h += pf ? '' : '<p class="sl"><b>모두 맞았어요.</b></p>';
    else if (!s.left.length) h += '<p class="sl"><b>틀린 문항을 모두 다시 풀었어요.</b></p>';
    if (c && c.ok == null && !c.ready && c.on) h += '<p class="sl">' + day(c.on) + '에 확인 시험이 나와요. 같은 유형의 새 지문입니다.</p>';
    h += '<div class="bt c">';
    if (left) h += bt(1, 'fix', (left === s.bad.length ? '틀린 ' : '남은 ') + left + '문항 다시 풀기');
    if (c && c.ok == null && c.ready) h += bt(!left && !pf, 'chk', '확인 시험 보기');
    if (c && c.ok != null) h += bt(0, 'chk', '확인 시험 ' + c.ok + ' / ' + c.n);
    h = head('목록') + (X.ce && X.o.cel ? X.o.cel.html(X.ce) : '') + (pf ? '<section class="omc pfc" id="omR">' + h + '</div></section>' : sec(h + '</div></div>', '', 'omR'));
    for (i = 0; i < X.n; i += 1) if (X.flag[i] && !X.sk[i]) { dot = true; if (X.pick[i] && s.bad.indexOf(X.nos[i]) < 0) g.push(X.nos[i]); }
    if (s.bad.length) {
      t = '<div class="in"><h2 class="ttl">틀린 문항</h2>';
      for (i = 0; i < s.bad.length; i += 1) {
        no = s.bad[i]; f = r.fx[no];
        a = pend(no) ? ['보내는 중', ''] : f && !f.nx ? f.r ? ['고침', ' g'] : ['정답 봄', ''] : ['남음', ' vh'];
        t += '<button class="orw' + (i ? '' : ' n1') + (a[1] === ' vh' ? '' : ' fx') + '" type="button" data-o="f' + no + '"><span class="a">' + no + '번</span><span class="b">' + esc(nm(no)) + '</span><span class="c' + a[1] + '">' + a[0] + '</span></button>';
      }
      h += sec(t + '</div>');
    }
    if (g.length) hg = sec('<div class="in"><h2 class="ttl">맞혔지만 헷갈린 문항</h2>' + g.map(function (x, j) { return '<div class="orq"' + (j ? '' : ' style="box-shadow:none"') + '><span class="a">' + x + '번</span><span class="b">' + esc(nm(x)) + '</span></div>'; }).join('') + '</div>', '', 'omG');
    if (!pf) h += hg;
    t = '<div class="in"><h2 class="ttl">내 답' + (pf ? '' : '<span>' + s.ok + ' / ' + s.n + ' 맞음</span>') + '</h2><div class="bd ro' + (pf ? ' gd' : '') + (wv ? ' wv' : '') + '">';
    for (i = 0; i < X.n; i += 1) {
      no = X.nos[i]; f = s.bad.indexOf(no) >= 0;
      t += '<div class="ce' + (X.sk[i] ? ' sk' : f ? ' x' : '') + (X.flag[i] && !X.sk[i] ? ' fl' : '') + '"><span class="n">' + no + '</span><span class="v"' + (wv ? ' style="animation-delay:' + Math.round(300 + i * Math.min(45, 1000 / X.n)) + 'ms"' : '') + '>' + (X.sk[i] ? '–' : X.pick[i] || '') + '</span><span class="vh">' + (X.sk[i] ? '채점하지 않음' : (X.pick[i] ? '' : '비움 ') + (f ? '틀림' : '맞음') + (X.flag[i] ? ', 헷갈림' : '')) + '</span></div>';
    }
    a = []; if (s.bad.length) a.push('줄을 그은 답 = 틀린 문항'); if (dot) a.push(pf ? '테두리만 금색 = 헷갈린 문항' : '금색 점 = 헷갈린 문항');
    draw(h + sec(t + '</div>' + (a.length ? '<p class="lgd">' + a.join(' · ') + '</p>' : '') + '</div>') + (pf ? hg : ''));
  }
  function pc1(a, b) { return b ? Math.max(0, Math.min(100, a * 100 / b)).toFixed(1) + '%' : '0'; }

  /* ------------------------------------------------------------ 틀린 문항 다시 풀기
     답 다시 고르기(모르는 어휘를 누르면 뜻) → 한 곳 더 누르기(요지 문장 · 이어 주는 말) → 서버가 «끝»이면 정답과 막힌 곳,
     «이어서»(fx.nx)면 칠한 문장의 어휘 둘 → 그 문장의 뜻 → 논리에서 막힌 아홉 유형만 근거 쓰기. 정답은 다 마친 뒤에 옴
     걸음의 상태 st[번호] = {l 눌러 본 어휘 {기본꼴: 1 · 핵심 문장의 것은 2}, p 다시 고른 답, q 더 누른 곳, e 맞게 눌렀는지, k 맞게 누른 문장, w 어휘 둘에서 고른 것, g 어법 두 걸음, wt 쓰던 근거} */
  function ty(no) { return X.r.ty[X.ix[no]] || ''; }
  function card(no) { return X.r.q[no] || null; }
  function gram(no) { return ty(no) === 'R11' && !!card(no); }
  function mid(no) { var f = X.r.fx[no], c = card(no); return gram(no) && !!f && !f.v && !!(c.f && c.f.r) && !own(X.dt, 'y' + no); }   /* 어법: 다시 고른 뒤 두 걸음이 남음 */
  function nxt(no) { var f = X.r.fx[no]; return !!(f && f.nx); }   /* 걸음이 남음 = 정답을 아직 모름 */
  function sts(no) { var c = card(no), f = X.r.fx[no], a = Q.steps(ty(no), c); return gram(no) && f && !(c.f && c.f.r) ? ['r'] : a; }
  function S(no) { var s = X.st[no]; if (!s || !s.l) s = X.st[no] = { l: {}, p: null, q: null, e: null, k: null, w: [], g: [] }; return s; }
  function pend(no) { return nxt(no) ? own(X.dt, 'y' + no) : own(X.dt, 'x' + no) && !X.r.fx[no]; }
  function done(no) { return !!X.r.fx[no] && !mid(no) && !nxt(no); }
  function top1(no) { var p = S(no).p, c = card(no); return p && c ? String(Q.order(c, p) || '').replace(/[^A-C]/g, '').charAt(0) : ''; }   /* 순서: 고른 차례의 첫 단락 */
  function also(no) {   /* 답을 고른 뒤 한 곳 더 누르는 걸음 k b w · 없으면 '' */
    var k = gram(no) ? '' : sts(no)[1] || '', c = card(no);
    return k === 'b' && !(c.cl && c.cl[top1(no)]) ? '' : k;
  }
  function curS(no) {   /* 지금 걸음 = r 답 · k b w 한 곳 더 · v 어휘 둘 · t 문장 뜻 · y 근거 쓰기 · f p 어법 · q 보내는 중 · '' 마침 */
    var f = X.r.fx[no], s, c;
    if (done(no)) return '';
    if (pend(no)) return 'q';
    s = S(no); c = card(no);
    if (mid(no)) return sts(no)[Math.max(1, Math.min(2, s.g.length + 1))];
    if (nxt(no)) return f.w ? 'y' : (c.kv || []).every(function (x, i) { return s.w[i] === 0; }) ? 't' : 'v';
    return s.p == null ? 'r' : also(no) || 'r';
  }
  function nextNo(no) {   /* 아직 다 풀지 않은 다음 번호 */
    var b = X.r.res.bad, i, j = b.indexOf(no), x;
    for (i = 1; i <= b.length; i += 1) { x = b[(j + i + b.length) % b.length]; if (x !== no && (!X.r.fx[x] || nxt(x)) && !pend(x)) return x; }
    return 0;
  }
  function openF(no) {
    X.y = w.pageYOffset || 0;
    if (!X.sub) { X.sub = 'f'; X.o.push(baseH() + '~f'); }
    toF(no);
  }
  function toF(no) { pause(); hold(350); X.am = ''; X.f = no; X.t = 0; X.vm = ''; X.gw = null; X.v = 'f'; fDraw(false); top0(); focus('omH'); }
  var LIVE = '<div class="ft lg mt0" id="omF"><div id="omQ" role="status" aria-live="polite"></div></div>';
  function fDraw(keep) {
    var no = X.f, b = X.r.res.bad, a;
    if (!keep || !$('omFb')) draw(head('목록', '', '<b>' + (b.indexOf(no) + 1) + '</b> / ' + b.length) + sec(band(no + '번', nm(no)) + '<div class="in" id="omFb"></div>' + LIVE, 'vs'));
    a = D.activeElement; a = a && $('omFb').contains(a) ? ['data-s', 'data-w', 'data-m'].map(function (k) { return a.getAttribute(k) != null ? '[' + k + '="' + a.getAttribute(k) + '"]' : ''; }).join('') : '';
    $('omFb').innerHTML = fBody(no); ev($('omFb')); fFoot();
    if (a) { a = $('omFb').querySelector(a); if (a) a.focus({ preventScroll: true }); }
    if ($('omAp')) { pA(); url(pth('a')); }
    pics(no); fit(1);
  }
  function wrt(no) { return Q.geu(ty(no), card(no)); }   /* 근거를 쓰는 문항 */
  function gq(c) { return Q.why(c, c.kn) ? c.kn : c.k[0]; }   /* 근거를 쓸 문장 */
  function hd(c, n) { var a = String(c.s[n]).replace(/\s+/g, ' ').trim().split(' '); return '<i lang="en">' + esc(a.slice(0, 3).join(' ')) + (a.length > 3 ? ' …' : '') + '</i> '; }   /* 문장의 앞머리 */
  function geuH(c, m, g) {   /* 내 근거 · 보기 답 · 이 문장도 맞아요. m = 누른 문장(없으면 문장마다 한 줄) · g = 쓴 글 */
    var h = '', n = m != null && Q.why(c, m) ? +m : c.k[0], a = Q.see(c).filter(function (x) { return Q.why(c, x); }), one = m != null || !!g;
    if (one) {
      h = '<dl class="gx">' + (g ? '<dt>내 근거</dt><dd>' + esc(g) + '</dd>' : '') + '<dt>보기 답</dt><dd class="b">' + (m != null && n === +m ? '' : hd(c, n)) + esc(Q.why(c, n)) + '</dd></dl>';
      a = a.filter(function (x) { return x !== n; });
    }
    if (a.length) h += '<div class="gy">' + (one ? '<p class="gq">이 문장도 맞아요</p>' : '') + a.map(function (x) { return '<p>' + (one || a.length > 1 ? hd(c, x) : '') + esc(Q.why(c, x)) + '</p>'; }).join('') + '</div>';
    return h;
  }
  function pics(no) {
    var me = X;
    [['omLq', 'q'], ['omLx', 'x']].forEach(function (a) {
      var e = $(a[0]);
      if (!e) return;
      e.onerror = function () { e.hidden = true; };
      url(pth(a[1], no)).then(function (u) { if (X === me && u && $(a[0]) === e) { e.src = u; e.hidden = false; } });
    });
  }
  var READ = { R08: 1, R09: 1, R10: 1, R23: 1 };   /* 보기를 알아야 근거를 찾는 유형 = 처음부터 보기를 보임 */
  function fBody(no) {
    var t = ty(no), c = card(no), a = sts(no), k = curS(no), f = X.r.fx[no], d = done(no), n2 = nxt(no), s = d ? null : S(no), g = gram(no), h = '', i, o = {}, tx, x, at, me, cc = c, T = isT() && !!c, r = k === 'r' || (k === 'q' && !n2 && (!c || g));
    if (g && a.length > 1) {
      at = d ? a.length : Math.max(0, a.indexOf(k));
      h += '<ol class="stp">';
      for (i = 0; i < a.length; i += 1) h += '<li class="' + (i < at ? 'dn' : i === at ? 'on' : '') + '"' + (i === at ? ' aria-current="step"' : '') + '>' + Q.sn(t, a[i]) + '</li>';
      h += '</ol>';
    }
    if (r) tx = !c ? Q.tx(t, Q.g(t) === 'l' ? hasA(no) ? 'a' : 'w' : 'w') : g ? Q.tx(t, 'a') : '답을 다시 고르세요.';
    else if (k === 'f') tx = '바르게 고친 꼴을 고르세요.';
    else if (k === 'p') tx = '그렇게 고치는 까닭을 고르세요.';
    if (T) h += (tx ? '<p class="ntc" style="margin-top:0!important" id="omI" tabindex="-1">' + esc(tx) + '</p>' : '') + (c.st ? '<p class="tx1">' + esc(c.st) + '</p>' : '') + (Q.g(t) === 'l' && hasA(no) ? audHTML(false) : '');
    else if (tx) h += '<p class="tx1" id="omI" tabindex="-1">' + esc(tx) + (!c ? '<br>' + (Q.g(t) === 'l' && hasA(no) ? '' : '시험지를 보며 다시 고르세요.') : '') + '</p>';
    x = (r && c && c.gl ? '모르는 어휘를 누르면 뜻이 나와요. ' : '') + (c && !T ? Q.nt(t) : '');
    if (x) h += '<p class="ntc"' + (tx ? '' : ' style="margin-top:0!important"') + '>' + esc(x) + '</p>';
    if (!c && hasA(no) && Q.g(t) === 'l') h += audHTML(false) + (hasP(no) ? '<img class="lq" id="omLq" alt="' + no + '번 문제" hidden>' : '');
    if (c) {
      if (T) o.ty = t;
      if (k === 'r') { if (g) o.tap = 'm'; if (c.gl) o.g = keys(s.l); }
      else if (k === 'k') o.tap = 's';
      else if (k === 'b' || k === 'w') { o.tap = 'w'; if (k === 'b') o.tb = top1(no); }
      else if (k === 'q' && !n2) {   /* 방금 누른 곳 */
        x = s.q == null ? '' : also(no);
        if (x === 'k') o.me = +s.q; else if (x) { o.tap = 'w'; o.dn = 1; o.mw = s.q; if (x === 'b') o.tb = top1(no); }
      } else if (n2) {
        o.me = k === 'y' || f.w ? gq(c) : c.kn; o.k = [o.me];
        if (k !== 'y' && !f.w) { o.vw = c.kv.map(function (y) { return y[0]; }); o.vi = c.kn; }
      } else {   /* 마침 · 어법의 두 걸음 */
        me = f.l && c.kn != null ? c.kn : f.k;
        if (me != null) o.me = +me;
        o.k = (wrt(no) ? Q.see(c) : c.k || []).concat(me == null ? [] : [+me]);
        o.c = true; o.a = (f.a || [])[0]; o.p = f.p;
        if (!d) { cc = {}; for (x in c) if (x !== 'f') cc[x] = c[x]; }
      }
      h += Q.pass(cc, o);
      if (d) {
        if (me != null && me === c.kn && c.km) h += '<p class="why"><span class="lb">칠한 문장의 뜻</span>' + esc(c.km[0]) + '</p>';
        if (wrt(no)) h += '<div class="gb">' + geuH(c, f.k != null && +f.k === me && (!f.l || f.g != null) ? me : null, f.g) + '</div>';
        else if (c.w) h += '<p class="why">' + esc(c.w) + '</p>';
        h += wds(c, f, g);
        if (g && c.f && c.f.p) h += '<p class="why">' + esc(c.f.p) + '</p>';
      }
    }
    if (k === 'r' || d || (k === 'q' && !n2 && !also(no)) || (c && READ[t] && !n2)) h += optH(no, k);
    if (d && T && (x = Q.sc(c))) h += '<div class="scp"><span class="lb">대본</span>' + x + '</div>';
    if (d && !c && (x = xOf(no))) h += '<img class="lq" id="omLx" alt="' + no + '번 해설"' + (+x[0] && +x[1] ? ' width="' + +x[0] + '" height="' + +x[1] + '"' : '') + ' hidden>';
    return h;
  }
  function wds(c, f, g) {   /* 어휘: 뜻을 물은 것은 한 줄씩 · 눌러 본 것은 이어서 */
    var h = '', z = '', sn = {}, l = (f.l || []).map(function (x) { return String(x).replace(/^\*/, ''); });
    function li(a, b, no) { h += '<li><b lang="en">' + esc(a) + '</b><span>' + esc(b) + '</span>' + (no ? '<em>다시 볼 어휘</em>' : '') + '</li>'; }
    if (!f.l) { if (!g) (c.v || []).forEach(function (x, i) { li(x[0], x[1], f.v && f.v[i] === 0); }); } else {
      (c.kv || []).forEach(function (x, i) { var m = Q.gw(c, x[0]), b = m ? m[0] : String(x[0]).toLowerCase(); sn['$' + b] = 1; li(x[0], x[1], f.w && f.w[i] || l.indexOf(b) >= 0); });
      l.forEach(function (b) { var m = Q.gw(c, b); if (m && !sn['$' + b]) z += (z ? ' · ' : '') + '<b lang="en">' + esc(b) + '</b> ' + esc(m[1]); });
    }
    return (h ? '<ul class="vl">' + h + '</ul>' : '') + (z ? '<p class="vp"><span class="lb">눌러 본 어휘</span>' + z + '</p>' : '');
  }
  function optH(no, k) {
    var c = card(no), f = done(no) ? X.r.fx[no] : null, op = c && Q.opts(c), first = X.pick[X.ix[no]], h = '', i, tap = k === 'r', p = f || tap ? -1 : S(no).p, cl, tg, A, B;
    for (i = 1; i <= 5; i += 1) {
      cl = ''; tg = '';
      if (f && (f.a || []).indexOf(i) >= 0) { cl = ' ok'; tg = '정답'; } else if (f && f.p === i) { cl = ' no'; tg = '고른 답'; }
      if (!tg && first === i) { tg = op ? '처음 고른 답' : '처음 답'; if (!f) cl = ' was'; }   /* 틀린 답이니 다시 고를 수 없음 */
      A = f ? '<div class="omo' + cl + '"' : '<button class="omo' + cl + '" type="button"' + (tap && first !== i ? ' data-o="r' + i + '"' : ' disabled' + (p === i ? ' aria-pressed="true"' : ''));
      B = f ? '</div>' : '</button>';
      h += A + (op ? '' : ' aria-label="' + i + '번' + (tg ? ', ' + tg : '') + '"' + (f ? ' role="img"' : '')) + '>' + (op ? '<span class="n">' + Q.N[i - 1] + '</span><span class="t"' + (/[a-z]{3}/i.test(op[i - 1]) ? ' lang="en"' : '') + '>' + op[i - 1] + '</span>' : '<span class="n">' + i + '</span>') + (tg ? '<em>' + tg + '</em>' : '') + B;
    }
    return '<div id="omO">' + (c && c.st && op && !isT() ? '<p class="qs">' + esc(c.st) + '</p>' : '<div style="height:16px"></div>') + '<div class="' + (op ? 'ol' : 'o5') + '">' + h + '</div>' + (tap ? bt(0, 'r0', '모르겠어요', '', 'omt') : '') + '</div>';
  }
  function ie(a) { a = a || []; return Q.ansTx(a) + (a[a.length - 1] === 1 || a[a.length - 1] === 3 ? '이에요.' : '예요.'); }   /* 일 · 삼은 받침이 있음 */
  function three(list, seed, p) {   /* 셋 가운데 고르기 · data-o = c0(맞음) c1 c2 */
    var a = mix(seed, list.map(function (t, i) { return [t, i]; }));
    return '<div class="ol">' + a.map(function (x) { return '<button class="omo" type="button" data-o="' + (p || 'c') + x[1] + '"><span class="t">' + esc(x[0]) + '</span></button>'; }).join('') + '</div>';
  }
  function had(no) {   /* 고른 답 한 줄 · 잘못 눌렀으면 바꾸기 */
    var p = S(no).p, op = Q.opts(card(no));
    return '<div class="pk"><p>고른 답 ' + (p ? '<span lang="en">' + Q.N[p - 1] + (op ? ' ' + op[p - 1] : '') + '</span>' : '모르겠어요') + '</p>' + bt(0, 'rb', '바꾸기', '', 'sm') + '</div>';
  }
  function fFoot() {
    var no = X.f, k = curS(no), c = card(no), s = done(no) ? null : S(no), f = X.r.fx[no], h = '', n, e = $('omF'), y = false, I = '<p class="h" id="omI" tabindex="-1">', lg = false;
    if (!e) return;
    if (k === 'r') { if (X.gw) h = '<p class="gw"><b lang="en">' + esc(X.gw[0]) + '</b><span>' + esc(X.gw[1]) + '</span></p>'; }
    else if (k === 'k' || k === 'b' || k === 'w') h = I + (k === 'b' ? '(' + top1(no) + ')의 ' : '') + esc(Q.tx(ty(no), 'a')) + '</p>' + had(no);
    else if (k === 'q') {
      h = X.net ? '<p class="h">연결이 끊겼어요.</p><p>고른 답은 남아 있어요. 이어지면 계속 풀 수 있어요.</p>' + bt(0, 're', '다시 보내기') + (nextNo(no) ? bt(1, 'nf', '다음 문항') : '') : '<p>' + (X.bad ? '지금은 닫힌 과제예요.' : '보내는 중이에요.') + '</p>';
    } else if (k === 'v') {
      lg = true;
      h = I + '어휘의 뜻을 고르세요.</p><p class="nt2">' + esc(Q.kl(ty(no), c)) + '</p>' + c.kv.map(function (x, i) {
        function b(j) { return ' type="button" data-o="v' + i + '_' + j + '" aria-pressed="' + (s.w[i] === j) + '"'; }
        return '<div class="vq" role="group" aria-label="' + esc(x[0]) + '"><div class="vw"><b lang="en">' + esc(x[0]) + '</b><button class="btn-line oms sm"' + b(3) + '>모르겠어요</button></div><div class="v3">' +
          mix(no + x[0], [[x[1], 0], [x[2], 1], [x[4], 2]]).map(function (z) { return '<button class="omo"' + b(z[1]) + '><span class="t">' + esc(z[0]) + '</span></button>'; }).join('') + '</div></div>';
      }).join('');
    } else if (k === 't') {
      lg = true;
      h = I + '칠한 문장의 뜻을 고르세요.</p><p class="nt2">' + c.kv.map(function (x) { return '<b lang="en">' + esc(x[0]) + '</b> ' + esc(x[1]); }).join(' · ') + '</p>' + three([c.km[0], c.km[1], c.km[3]], no + 't', 't') + bt(0, 't3', '모르겠어요', '', 'omt');
    } else if (k === 'y') {
      y = true;
      h = I + esc(Q.tx(ty(no), 'y')) + '</p><input class="ytx" id="omYt" type="text" maxlength="100" autocomplete="off" autocorrect="off" autocapitalize="off" spellcheck="false" enterkeyhint="done" placeholder="무엇을 보고 알았나요?" aria-labelledby="omI" value="' + esc(s.wt || '') + '">' +
        '<div class="two">' + bt(0, 'y0', '모르겠어요') + bt(1, 'y1', '확인') + '</div>';
    } else if (k === 'f' || k === 'p') {
      lg = true; n = s.g.length ? s.g[0] : -1;
      if (k === 'f') h = '<p class="h ' + (f.r ? 'ok">맞았어요. 틀린 곳은 ' : 'no">틀린 곳은 ') + ie(f.a) + '</p>' + three([c.f.r].concat((c.f.x || []).slice(0, 2)), no + 'f');
      else h = '<p class="h ' + (n ? 'ok">맞았어요. ' : 'no">바른 꼴은 ') + '<span lang="en">' + esc(c.f.r) + '</span>' + (n ? '' : '입니다.') + '</p>' + three([c.f.p].concat((c.f.y || []).slice(0, 2)), no + 'p');
    } else {
      lg = true; h = X.vm || '';
      if (h) { /* 어법의 까닭까지 방금 마침 = 그 한 줄이면 됨 */ } else if (f.r) h += I.replace('"h"', '"h ok"') + '맞았어요.</p>'; else h += I.replace('"h"', '"h no"') + '정답은 ' + ie(f.a) + '</p>';
      n = Q.wy(f.c);
      if (n) h += '<p class="wy"><span class="lb">막힌 곳</span><b>' + n.a + '</b>' + (n.b ? ' ' + n.b : '') + '</p>';
      if (c && c.e) h += '<p>' + esc(c.e) + '</p>';
      n = nextNo(no);
      h += n ? bt(1, 'nf', '다음 문항') : bt(1, 'res', '결과 보기');
    }
    $('omQ').innerHTML = h;
    e.className = 'ft' + (y ? ' yy' : lg ? ' lg' : '') + (h ? '' : ' mt0');
  }
  /* 고른 문장과 쓰는 칸이 함께 보이게: 자판이 올라오면(보이는 높이만 줄어듦) 아래 판을 자판 위로 올리고, sc 면 글을 밀어 고른 문장을 판 위에 둠 */
  function fit(sc) {
    var f = $('omF'), q = X && X.v === 'f' && f && f.parentNode, i = $('omYt'), m, v = w.visualViewport, H = D.documentElement.clientHeight || w.innerHeight, top = 0, bot = H, up = false, n, r, z, y;
    if (!q) return;
    if (i && D.activeElement === i && v && v.scale < 1.05) { top = v.offsetTop; bot = Math.min(H, v.offsetTop + v.height); up = H - v.height > 80; }
    y = up ? Math.round(H - v.height) + 'px' : '';
    if (q.style.marginBottom !== y) q.style.marginBottom = y;
    m = X.o.app.querySelector('.od-s.me');
    for (n = 0; n < 4; n += 1) {
      f.style.transform = '';
      r = f.getBoundingClientRect();
      if (up && r.bottom > bot + 1) { f.style.transform = 'translateY(' + Math.round(bot - r.bottom) + 'px)'; r = f.getBoundingClientRect(); }
      if (!sc || !m) return;
      z = m.getBoundingClientRect();
      y = z.bottom > r.top - 10 ? Math.min(z.bottom - r.top + 10, z.top - top - 8) : z.top < top + 8 ? z.top - top - 8 : 0;
      if (Math.abs(y) < 2) return;
      w.scrollBy(0, y);
    }
  }
  function sent() { var no = X.f; if (X.v === 'f' && pend(no)) fFoot(); }
  function glideF() {   /* 고르는 자리(보기 다섯)가 화면에 들어오게 */
    var o = $('omO'), f = $('omF'), r, v = w.innerHeight, b;
    if (!o) return;
    r = o.getBoundingClientRect(); b = f && getComputedStyle(f).position === 'sticky' ? f.offsetHeight : 0;
    if (r.bottom <= v - b && r.top >= 0) return;
    glide((w.pageYOffset || 0) + (r.height > v - b - 20 ? r.top - 12 : r.bottom - (v - b) + 12));
  }
  function tapG(b) {   /* 답을 다시 고르는 동안 지문의 어휘를 누름 = 뜻을 보이고 적어 둠 */
    var no = X.f, c = card(no), s, g;
    if (X.v !== 'f' || curS(no) !== 'r') return;
    g = Q.gw(c, b); if (!g) return;
    s = S(no); X.gw = [g[0], g[1]];
    if (g[2] && !own(s.l, g[0]) && keys(s.l).length < 40) { s.l[g[0]] = own(Q.gk(c), g[0]) ? 2 : 1; lput(); }
    if (own(s.l, g[0])) [].forEach.call(X.o.app.querySelectorAll('.od-g'), function (e) { if (e.getAttribute('data-g') === g[0]) e.className = 'od-g on'; });
    fFoot();
  }
  function tapP(k, v) {   /* 지문에서 누름 */
    var no = X.f, k2 = curS(no), s;
    if (X.v !== 'f') return;
    if (k === 'm') { if (k2 === 'r') repick(+v); return; }
    if (k2 !== 'k' && k2 !== 'b' && k2 !== 'w' || (k === 's') !== (k2 === 'k')) return;
    s = S(no); s.q = v; s.e = Q.hit(ty(no), card(no), k2, v, k2 === 'b' ? top1(no) : '') ? 1 : 0; s.k = k2 === 'k' && s.e ? +v : null;
    send1(no);
  }
  function repick(p) {   /* 답을 다시 고름 → 한 곳 더 누르기(없으면 바로 보냄) */
    var no = X.f, s, k;
    if (curS(no) !== 'r' || held() || p && p === X.pick[X.ix[no]]) return;
    s = S(no); s.p = p; s.q = s.e = s.k = null; X.gw = null; X.vm = '';
    k = also(no);
    if (!k) { if (!p && !gram(no) && sts(no)[1] === 'b') s.e = 0; send1(no); return; }
    hold(350); lput(); fDraw(true); focus('omI');
    k = X.o.app.querySelector(k === 'b' ? '.od-w' : '.od'); if (k) glide((w.pageYOffset || 0) + k.getBoundingClientRect().top - (curS(no) === 'b' ? w.innerHeight * .3 : 14));
  }
  function send1(no) {
    var s = S(no), d = { p: s.p, e: s.e, l: keys(s.l).map(function (b) { return (s.l[b] === 2 ? '*' : '') + b; }) };
    if (s.k != null) d.k = s.k;
    hold(350); X.gw = null; X.vm = '';
    put('x' + no, d); fDraw(true); dirty(0);
  }
  function again1() {   /* 잘못 고른 답 바꾸기 */
    var no = X.f;
    if (!/^[kbw]$/.test(curS(no))) return;
    S(no).p = null; hold(350); lput(); fDraw(true); focus('omI'); glideF();
  }
  function pickV(i, j) {   /* 어휘의 뜻: 다 고르면 저절로 다음으로 */
    var no = X.f, s, c = card(no), a, e;
    if (curS(no) !== 'v') return;
    s = S(no); s.w[i] = j;
    a = c.kv.map(function (x, n) { return s.w[n] == null ? null : s.w[n]; });
    if (a.indexOf(null) >= 0) { lput(); fFoot(); e = X.o.app.querySelector('[data-o="v' + i + '_' + j + '"]'); if (e) e.focus({ preventScroll: true }); return; }
    hold(350);
    if (a.some(function (x) { return x; })) { put('y' + no, { w: a }); fDraw(true); dirty(0); } else { lput(); fDraw(true); focus('omI'); }
  }
  function pickT(j) {   /* 칠한 문장의 뜻 */
    var no = X.f;
    if (curS(no) !== 't') return;
    hold(350); put('y' + no, { w: S(no).w.slice(0, card(no).kv.length), m: j }); fDraw(true); dirty(0);
  }
  function wrote(ok) {   /* 근거 쓰기: 확인 · 모르겠어요 */
    var no = X.f, e = $('omYt'), t;
    if (X.v !== 'f' || curS(no) !== 'y' || !e || held()) return;
    t = ok ? String(e.value).replace(/\s+/g, ' ').trim().slice(0, 100) : '';
    if (ok && !t) { e.focus(); return; }
    hold(350); e.blur();
    put('y' + no, { g: t, k: gq(card(no)) }); fDraw(true); dirty(0);
  }
  function choose(j) {   /* 어법: 바른 꼴 · 까닭 */
    var no = X.f, k = curS(no), s, c = card(no);
    if (held() || k !== 'f' && k !== 'p') return;
    hold(350);
    s = S(no); s.g.push(j ? 0 : 1);
    if (s.g.length >= 2) {
      X.vm = '<p class="h ' + (j ? 'no">까닭: ' + esc(c.f.p) : 'ok">까닭도 맞았어요.') + '</p>';
      put('y' + no, { v: s.g.slice(0, 2) });
      X.r.fx[no].v = s.g.slice(0, 2); delete X.st[no];
      dirty(0);
    }
    lput(); fDraw(true); focus('omI');
  }
  function nf() { var n = nextNo(X.f); if (n) toF(n); else back(); }

  /* ------------------------------------------------------------ 확인 시험 */
  function takeC(r) {
    var m = r.me || {}, l, d, k, i;
    r.it = r.it || []; r.vo = r.vo || [];
    X.r = r; X.fa = String(r.on || ''); X.it = r.it; X.cp = nums(m.pick, r.it.length, 0); X.vp = nums(m.vp, r.vo.length, 0); X.dt = {}; X.bad = false; X.net = false;
    l = kept(r, m); d = l.d;
    if (!r.res) for (k in d) if (own(d, k)) {
      i = +k.slice(1);
      if (l.old && (k.charAt(0) === 'p' ? X.cp : X.vp)[i] > 0) continue;
      if (k.charAt(0) === 'p' && i < X.cp.length) { X.cp[i] = +d[k]; put(k, +d[k]); }
      if (k.charAt(0) === 'v' && i < X.vp.length) { X.vp[i] = +d[k]; put(k, +d[k]); }
    }
    X.pa = !!l.pa; X.ox = {}; X.cur = 0;
    for (i = 0; i < X.cp.length && X.cp[i]; i += 1) { /* 첫 빈 문항 */ }
    X.i = i < X.cp.length ? i : r.vo.length && cnt(X.vp) < X.vp.length ? i : 0; X.cur = Math.min(i, Math.max(0, X.cp.length - 1));
    if (r.res) { X.pa = false; lput(); drawCR(); } else if (!r.ready) {
      X.v = 'chkw';
      draw(head('목록') + sec(band('확인 시험') + '<div class="in st0"><h2>' + esc(r.title) + '</h2><p class="ex">' + day(r.on) + '부터 볼 수 있어요. 같은 유형의 새 지문입니다.</p><div class="bt c">' + bt(1, 'back', '뒤로') + '</div></div>'));
    } else if (X.pa && X.i < X.it.length) drawP(); else drawC();
    if (keys(X.dt).length) dirty(400);
    tell();
  }
  function pages() { return X.it.length + (X.r.vo.length ? 1 : 0); }
  function dots() { var h = '', i; for (i = 0; i < pages(); i += 1) h += '<i class="' + ((i < X.it.length ? X.cp[i] : cnt(X.vp) === X.vp.length) ? 'f' : '') + (i === X.i ? ' c' : '') + '"></i>'; return '<div class="dots" aria-hidden="true">' + h + '</div>'; }
  function navC() {
    var l = X.i === pages() - 1, h = holes() + X.vp.length - cnt(X.vp);
    return '<div class="nv"' + (X.i ? '' : ' style="grid-template-columns:1fr"') + '>' + (X.i ? bt(0, 'cb', '이전') : '') + (l ? bt(!h, 'end', '채점하기') : bt(1, 'cf', '다음')) + '</div>';
  }
  function drawC() {
    var x = X.it[X.i], h, i, v = X.i >= X.it.length;
    X.v = 'chk'; X.ask = false;
    h = band(v ? '어휘' : (X.i + 1) + '번', v ? '' : Q.nm(x.ty)) + '<div class="in">' + dots();
    if (v) {
      h += '<p class="tx1">어휘의 뜻을 고르세요.</p>';
      for (i = 0; i < X.r.vo.length; i += 1) h += '<div class="vq"><h3 lang="en" id="omV' + i + '">' + esc(X.r.vo[i][0]) + '</h3><div class="ol" role="group" aria-labelledby="omV' + i + '">' + X.r.vo[i][1].map(function (t, j) { return '<button class="omo" type="button" data-o="w' + i + '_' + (j + 1) + '" aria-pressed="' + (X.vp[i] === j + 1) + '"><span class="t">' + esc(t) + '</span></button>'; }).join('') + '</div></div>';
    } else {
      h += (Q.nt(x.ty) ? '<p class="ntc" style="margin-top:0!important">' + esc(Q.nt(x.ty)) + '</p>' : '') + Q.pass(x.q, {}) + '<p class="qs">' + esc(x.q && x.q.st || '알맞은 답을 고르세요.') + '</p>' + cOpt(x);
      if (!X.i || X.pa) h += bt(0, 'pa', '종이로 풀었어요', '', 'omt');
    }
    draw(head('그만', '확인 시험', '<b>' + (X.i + 1) + '</b> / ' + pages()) + sec(h + '</div><div class="ft"><div id="omQ">' + navC() + '</div></div>', 'vs'));
  }
  function cOpt(x) {
    var op = Q.opts(x.q), h = '', i;
    for (i = 1; i <= 5; i += 1) h += '<button class="omo" type="button" data-o="o' + i + '" aria-pressed="' + (X.cp[X.i] === i) + '"' + (op ? '' : ' aria-label="' + i + '번"') + '>' + (op ? '<span class="n">' + Q.N[i - 1] + '</span><span class="t"' + (/[a-z]{3}/i.test(op[i - 1]) ? ' lang="en"' : '') + '>' + op[i - 1] + '</span>' : '<span class="n">' + i + '</span>') + '</button>';
    return '<div class="' + (op ? 'ol' : 'o5') + '" id="omO">' + h + '</div>';
  }
  function press1(e) { var a = e.parentNode.children, i; for (i = 0; i < a.length; i += 1) a[i].setAttribute('aria-pressed', String(a[i] === e)); }
  function drawP() {   /* 종이로 풀었음 = 번호판만 */
    X.v = 'pap'; X.pa = true; X.ask = false;
    draw(head('그만', '확인 시험', bt(0, 'np', '지문 보기', '', 'sm')) + board() + '<div class="omd" id="omDk"><div class="say" id="omS" role="status"></div><div id="omQ">' + padHTML() + '</div></div>', 'omg');
    pad(); see();
  }
  function drawCR() {
    var r = X.r, s = r.res, h, i, x, a, ok;
    X.v = 'chkr';
    h = band('확인 시험') + '<div class="in"><p class="rl">맞은 문항</p><div class="rv"><b>' + s.ok + '<small>/ ' + s.n + '</small></b></div><div class="bar" aria-hidden="true"><i style="width:' + pc1(s.ok, s.n) + '"></i></div>' +
      (+s.vn ? '<p class="rm">어휘 <b>' + s.vok + ' / ' + s.vn + '</b></p>' : '') + (s.ok === s.n && (!s.vn || s.vok === s.vn) ? '<p class="sl"><b>모두 맞았어요.</b></p>' : '') + '<div class="bt c">' + bt(1, 'back', '뒤로') + '</div></div>';
    h = head('목록') + sec(h, '', 'omR') + '<section class="cdx omc"><div class="in"><h2 class="ttl">문항마다 보기</h2>';
    for (i = 0; i < X.it.length; i += 1) {
      x = X.it[i]; a = r.a && r.a[i] || []; ok = X.cp[i] > 0 && a.indexOf(X.cp[i]) >= 0;
      h += '<button class="orw' + (i ? '' : ' n1') + '" type="button" data-o="x' + i + '" aria-expanded="' + !!X.ox[i] + '" aria-controls="omX' + i + '"><span class="a">' + (i + 1) + '번</span><span class="b">' + esc(Q.nm(x.ty)) + (x.src ? '<small>' + esc(x.src) + '</small>' : '') + '</span><span class="c">' + (ok ? '맞음' : X.cp[i] ? '틀림' : '비움') + '</span></button><div class="exb" id="omX' + i + '"' + (X.ox[i] ? '>' + exH(i) : ' hidden>') + '</div>';
    }
    h += '</div></section>';
    if (r.vo.length && r.va) {
      h += '<section class="cdx omc"><div class="in"><h2 class="ttl">어휘</h2><ul class="vl" style="margin-top:0">';
      for (i = 0; i < r.vo.length; i += 1) h += '<li><b lang="en">' + esc(r.vo[i][0]) + '</b><span>' + esc(r.vo[i][1][r.va[i] - 1]) + '</span>' + (X.vp[i] === r.va[i] ? '' : '<em>다시 볼 어휘</em>') + '</li>';
      h += '</ul></div></section>';
    }
    draw(h);
  }
  function exH(i) {
    var x = X.it[i], c = {}, k, e = X.r.ex && X.r.ex[i] || {}, a = X.r.a && X.r.a[i] || [], op, h, j, cl, tg;
    for (k in x.q) if (own(x.q, k)) c[k] = x.q[k];
    for (k in e) if (own(e, k) && e[k] != null) c[k] = e[k];
    j = Q.geu(x.ty, c);
    h = (Q.nt(x.ty) ? '<p class="ntc" style="margin-top:0!important">' + esc(Q.nt(x.ty)) + '</p>' : '') + Q.pass(c, { a: a[0], p: X.cp[i], k: j ? Q.see(c) : c.k, c: true });
    if (j) h += '<div class="gb">' + geuH(c, null, '') + '</div>'; else if (c.w) h += '<p class="why">' + esc(c.w) + '</p>';
    if (c.f && c.f.p) h += '<p class="why">' + esc(c.f.p) + '</p>';
    op = Q.opts(c);
    if (c.st && op) h += '<p class="qs">' + esc(c.st) + '</p>';
    if (op) {
      h += '<div class="ol">';
      for (j = 1; j <= 5; j += 1) { cl = a.indexOf(j) >= 0 ? ' ok' : X.cp[i] === j ? ' no' : ''; tg = cl === ' ok' ? '정답' : cl ? '고른 답' : ''; h += '<div class="omo' + cl + '"><span class="n">' + Q.N[j - 1] + '</span><span class="t">' + op[j - 1] + '</span>' + (tg ? '<em>' + tg + '</em>' : '') + '</div>'; }
      h += '</div>';
    }
    h += '<p class="why">정답 ' + Q.ansTx(a) + (X.cp[i] && a.indexOf(X.cp[i]) < 0 ? ' · 고른 답 ' + Q.N[X.cp[i] - 1] : '') + (c.e ? '<br>' + esc(c.e) : '') + '</p>';
    return h;
  }

  /* ------------------------------------------------------------ 여럿일 때의 목록 */
  function lst() {
    var me = X;
    X.o.rows(function (a, s) {   /* s = 스스로 풀기 {l: 줄들(y 해), er 못 받음} · 없으면 옛 서버 */
      var h = '', g = '', i, y = '', r = [];
      if (X !== me) return;
      if (!a) { info(me.o.net(), true); return; }
      if (!a.length && !(s && (s.er || s.l.length))) { me.o.on.close(); return; }
      function row(x, one) { r.push(x); return '<button class="orw' + (one ? ' n1' : '') + '" type="button" data-o="g' + (r.length - 1) + '"><span class="b">' + esc(x.t) + (x.s ? '<small>' + esc(x.s) + '</small>' : '') + '</span><span class="c">' + esc(x.g) + '</span></button>'; }
      X.v = 'list'; X.rw = r;
      for (i = 0; i < a.length; i += 1) h += row(a[i], !i);
      if (h) h = sec(band('OMR 채점') + '<div class="in" style="padding-top:6px;padding-bottom:4px">' + h + '</div>', '', 'omL0');
      if (s && (s.er || s.l.length)) {
        for (i = 0; i < s.l.length; i += 1) {
          if (s.l[i].y && s.l[i].y !== y) { y = s.l[i].y; g += '<h2 class="yh">' + esc(y) + '년</h2>' + row(s.l[i], true); } else g += row(s.l[i], !i);
        }
        if (s.er) g += '<div class="lrt"' + (g ? ' style="border-top:1px solid var(--om-ln)"' : '') + '><p>스스로 풀 시험을 불러오지 못했어요.</p>' + bt(0, 'again', '다시 불러오기', '', 'sm') + '</div>';
        h += sec((h ? '<div class="shh"><h2 class="sec">스스로 풀기</h2></div>' : band('스스로 풀기')) + '<div class="in" style="padding-top:6px;padding-bottom:4px">' + g + '</div>', '', 'omL1');
      }
      draw(head('목록') + h);
    });
  }

  /* ------------------------------------------------------------ 주소와 뒤로 */
  function baseH() { return X.k === 'chk' ? '#c=' + X.id : '#o=' + (X.k === 'list' ? 'all' : X.id); }
  function pop() {
    if (X.sub === 'b') { X.sub = ''; X.ask = false; hold(300); drawQ(true); return; }   /* 답안지 → 보던 문항 */
    X.sub = ''; pause(); lput(); drawRes(); w.scrollTo(0, X.cg ? 0 : X.y || 0); celGo(); }
  function back() {
    if (!X) return;
    if (X.ask) { if (!X.busy) noAsk(); return; }
    if (X.sub) { pop(); X.o.pop(baseH()); return; }
    X.o.on.close(X.k);
  }
  function hash(h) {   /* class.html 의 주소 바뀜 · true = 여기서 다 함 */
    var b, s;
    if (!X) return false;
    b = baseH(); h = String(h || '');
    if (h !== b && h.indexOf(b + '~') !== 0) return false;
    s = h.length > b.length ? h.slice(b.length + 1) : '';
    if (s === X.sub) return true;
    if (!s && X.sub) { pop(); return true; }
    X.o.swap(b + (X.sub ? '~' + X.sub : ''));
    return true;
  }

  /* ------------------------------------------------------------ 누름 */
  function click(e) {
    var n = e.target, a, i, m;
    if (!X) return;
    while (n && n !== D && !(n.getAttribute && (n.getAttribute('data-o') || n.getAttribute('data-g') != null || (n.getAttribute('role') === 'button' && /(^| )od-/.test(n.className))))) n = n.parentNode;
    if (!n || n === D || !X.o.app.contains(n) || n.disabled) return;
    e.preventDefault();
    a = n.getAttribute('data-o');
    if (held() && !/^(back|again|play|b10|run)$/.test(a || '')) return;
    if (!a) { ['g', 's', 'w', 'm'].some(function (k) { var v = n.getAttribute('data-' + k); if (v == null) return false; if (k === 'g') tapG(v); else tapP(k, v); return true; }); return; }
    i = parseInt(a.slice(1), 10);
    if (a === 'back') back();
    else if (a === 'again') load();
    else if (a === 's1') start(X.r.mins ? 1 : 0);
    else if (a === 's0') start(0);
    else if (a === 'run') toggle();
    else if (a === 'play') press();
    else if (a === 'b10') { if (playing()) play(Math.max(0, X.t - 10), X.stop); else { X.t = Math.max(0, X.t - 10); if (X.au && X.au.readyState) { try { X.au.currentTime = X.t; } catch (x) { X.want = X.t; } } pA(); } }
    else if (a === 'fl') flag();
    else if (a === 'qb') sheet();
    else if (X.v === 'q' && (a === 'cb' || a === 'cf')) qGo(a === 'cf' ? 1 : -1);
    else if (a === 'end') { if (X.v === 'chk' || X.v === 'pap' || X.v === 'go' || X.v === 'qb') ask(); }
    else if (a === 'endy') end();
    else if (a === 'endn') { if (!X.busy) noAsk(); }
    else if (a === 'fix') { m = X.r.res.left.filter(function (x) { return !pend(x); }); if (m.length) openF(m[0]); }
    else if (a === 'chk') X.o.on.go('c', X.id);
    else if (a === 'rb') again1();
    else if (a === 'y1' || a === 'y0') wrote(a === 'y1');
    else if (a === 'nf') nf();
    else if (a === 'res') back();
    else if (a === 're') { X.net = false; fFoot(); save(false); }
    else if (a === 'pa') { drawP(); lput(); top0(); }
    else if (a === 'np') { X.pa = false; X.i = X.cur; lput(); drawC(); top0(); }
    else if (a === 'cb' || a === 'cf') {
      hold(300); X.i += a === 'cf' ? 1 : -1;
      if (X.pa && X.i < X.it.length) { X.cur = X.i; drawP(); } else drawC();
      top0(); focus('omH');
    }
    else if (/^n\d+$/.test(a)) { if (X.v !== 'qb') go2(i); else if (!X.busy) qAt(i); }
    else if (/^d[1-5]$/.test(a)) digit(i);
    else if (/^f\d+$/.test(a)) openF(i);
    else if (/^c[0-2]$/.test(a)) choose(i);
    else if (/^r[0-5]$/.test(a)) repick(i);
    else if (/^v\d_[0-3]$/.test(a)) pickV(i, +a.charAt(a.length - 1));
    else if (/^t[0-3]$/.test(a)) pickT(i);
    else if (/^o[1-5]$/.test(a)) { if (X.ask) return; if (X.cp[X.i] !== i) { X.cp[X.i] = i; put('p' + X.i, i); dirty(); press1(n); m = X.o.app.querySelectorAll('.dots i')[X.i]; if (m) m.className = 'f c'; $('omQ').innerHTML = navC(); } }
    else if (/^w\d+_[1-3]$/.test(a)) { if (X.ask) return; m = a.slice(1).split('_'); if (X.vp[+m[0]] !== +m[1]) { X.vp[+m[0]] = +m[1]; put('v' + m[0], +m[1]); dirty(); press1(n); $('omQ').innerHTML = navC(); } }
    else if (/^x\d+$/.test(a)) { X.ox[i] = !X.ox[i]; n.setAttribute('aria-expanded', String(X.ox[i])); m = $('omX' + i); m.hidden = !X.ox[i]; m.innerHTML = X.ox[i] ? exH(i) : ''; ev(m); }
    else if (/^g\d+$/.test(a)) { if (X.rw[i]) X.o.on.go(X.rw[i].c, X.rw[i].id); }
  }
  function key(e) {
    var t = e.target, k = e.key, n = { ArrowLeft: -1, ArrowRight: 1 }[k], g, i;
    if (!X || e.altKey || e.ctrlKey || e.metaKey) return;
    if (t && t.id === 'omYt') { if (k === 'Enter' && !e.isComposing && e.keyCode !== 229) { e.preventDefault(); wrote(true); } return; }   /* 글자 쓰는 중 */
    if (k === 'Escape' && X.ask) { back(); return; }
    if ((k === 'Enter' || k === ' ') && t && t.getAttribute && t.getAttribute('role') === 'button' && X.o.app.contains(t)) { click(e); return; }
    if (X.ask || X.busy) return;
    if (X.v === 'go' || X.v === 'pap') {
      if (/^[1-5]$/.test(k)) { if (!e.repeat) { X.ld = 0; digit(+k); } return; }
      if (k === 'ArrowUp' || k === 'ArrowDown') { g = $('omB') && getComputedStyle($('omB').firstChild).gridTemplateColumns.split(' ').length; n = k === 'ArrowUp' ? -g : g; }
      if (n) { e.preventDefault(); i = X.cur + n; while (i >= 0 && i < arr().length && skp(i)) i += n > 0 ? 1 : -1; if (i >= 0 && i < arr().length) go2(i); }
    } else if (X.v === 'q') { if (/^[1-5]$/.test(k)) { if (!e.repeat) { X.ld = 0; digit(+k); } } else if (n && !held()) { e.preventDefault(); qGo(n); } }
    else if (X.v === 'f' && /^[1-5]$/.test(k) && curS(X.f) === 'r' && !e.repeat) repick(+k);
    else if (X.v === 'chk' && /^[1-5]$/.test(k) && X.i < X.it.length) { g = X.o.app.querySelector('[data-o="o' + k + '"]'); if (g) g.click(); }
  }
  function hide() { if (X && X.r && (X.k === 'omr' || X.k === 'chk')) { lput(); if (keys(X.dt).length) save(true); } }
  function show() {   /* 돌아옴 = 서버 시각으로 다시 맞춤 */
    if (!X) return;
    if (X.v === 'go' && X.clk) { tick(); clk(); save(false, true); } else if (X.net && keys(X.dt).length) save(false);
    wake();
  }
  D.addEventListener('click', click);
  D.addEventListener('keydown', key);
  D.addEventListener('input', function (e) { var t = e.target; if (X && X.v === 'f' && t && t.id === 'omYt' && curS(X.f) === 'y') { S(X.f).wt = t.value; lput(); } });   /* 쓰던 글 = 글자마다 이 기기에 */
  D.addEventListener('mousedown', function (e) { var i = X && $('omYt'), f = i && $('omF'); if (f && e.target !== i && D.activeElement === i && f.contains(e.target)) e.preventDefault(); });   /* 단추를 누르는 순간 자판이 내려가 판이 움직이면 헛눌림 */
  D.addEventListener('focusin', function (e) { if (X && e.target && e.target.id === 'omYt') setTimeout(function () { fit(1); }, 60); });
  D.addEventListener('focusout', function (e) { if (X && e.target && e.target.id === 'omYt') setTimeout(function () { fit(0); }, 60); });
  w.addEventListener('scroll', function () { if (X && $('omYt')) fit(0); }, { passive: true });
  w.addEventListener('resize', function () { if (X && $('omYt')) fit(D.activeElement === $('omYt')); });
  if (w.visualViewport && w.visualViewport.addEventListener) { w.visualViewport.addEventListener('resize', function () { if (X && X.v === 'f') fit($('omYt') && D.activeElement === $('omYt')); });   /* 주소줄이 접힐 때는 자리만 */ w.visualViewport.addEventListener('scroll', function () { if (X && $('omYt')) fit(0); }); }
  D.addEventListener('visibilitychange', function () { if (D.visibilityState === 'hidden') hide(); else show(); });
  w.addEventListener('pagehide', hide);
  w.addEventListener('online', function () { if (X && X.r && keys(X.dt).length) save(false); });
  setInterval(tick, 500);

  /* ------------------------------------------------------------ 열고 닫기
     o = {kind 'omr'|'chk'|'list', id, key, title, api(L), app, esc, net(), hold(n), sess(), drawn(), rows(cb(과제 줄, 스스로 풀기)), cel(없으면 안 씀),
          self(cb) 스스로 풀기 줄인지(목록을 아직 못 받았으면 받은 뒤 cb),
          push(h) 기록 쌓기, pop(h) 한 겹 뒤로, swap(h) 바꿔치기,
          on: {close(종류), gone(r) → 처리했으면 true, omr(id, 줄의 칸, 과제), chk(id, s), go('o'|'c', id)}} */
  function open(o) {
    close();
    Q = w.LecOmrD;
    css();
    X = { o: o, k: o.kind, id: String(o.id || 'all'), v: '', r: null, dt: {}, st: {}, tk: 0, sq: 0, fl: 0, url: {}, t: 0, want: null, stop: 0, sub: '', pick: [], cp: [], vp: [], vo: [], pz: 0, used: 0, run: 0, t0: 0, tp: 0, ck: 0, fa: 0, nw: 0, sf: 0, pk: null, cn: '', cur: null };
    load();
    return true;
  }
  function close() {
    var me = X, a;
    if (!me) return;
    hide(); tell();
    if (me.tm) clearTimeout(me.tm);
    X = null;
    if (me.wl) { try { me.wl.release(); } catch (e) { /* 없음 */ } me.wl = null; }
    a = me.au; me.au = null;
    if (a) { try { a.pause(); a.removeAttribute('src'); a.load(); } catch (e2) { /* 없음 */ } mediaOff(); }
  }
  w.LecOmr = { open: open, close: close, hash: hash, isOpen: function () { return !!X; }, id: function () { return X ? X.k + ':' + X.id : ''; } };
}(window));
