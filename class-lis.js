/* 히즈클래스 · 듣기(풀고 채점) · 수업 자료(문서 · 사진) 학생 화면 (12-27 · LI1)
   class.html 이 처음 열 때 한 번만 읽음 · ES5 · window.LecLis = {open, close, hash, isOpen}
   듣기: 소리에 맞춰 문항 그림이 저절로 넘어감 → 1~5 를 고름 → 다 고르면 채점 → 틀린 문항만 다시 듣기 → 해설
     - 정답과 해설 그림은 채점한 뒤에만 서버가 줌(이 파일에는 채점 전에 정답이 없음)
     - 고른 답은 2초 뒤 · 화면을 떠날 때 저장 · 이 기기에도 남겨 둠(연결이 끊겨도 잃지 않게)
   문서: 쪽 그림을 위아래로 이어 보여 줌 · 저장은 선생님이 허락한 것만
   점수 · 순위 · 연속 기록 말은 쓰지 않음 */
(function (w) {
  'use strict';
  var D = w.document, X = null;
  var LS0 = 'lec-lis0';   /* 이 기기에 남기는 고른 답 {열쇠 표시: {듣기 id: {p, s, t, at}}} · 나갈 때 class.html 이 지움 */
  var CK = '<svg width="15" height="15" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 8.6l3.3 3.3L13 4.8"/></svg>';
  var XX = '<svg width="13" height="13" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" aria-hidden="true"><path d="M3.5 3.5l9 9M12.5 3.5l-9 9"/></svg>';
  var PAUSE = '<svg width="22" height="22" viewBox="0 0 24 24" fill="#144733" aria-hidden="true"><rect x="5.5" y="4" width="4.6" height="16" rx="1.4"/><rect x="13.9" y="4" width="4.6" height="16" rx="1.4"/></svg>';
  var PLAY = '<svg width="22" height="22" viewBox="0 0 24 24" fill="#144733" aria-hidden="true"><path d="M8 4.6v14.8a.9.9 0 0 0 1.4.75l11-7.4a.9.9 0 0 0 0-1.5l-11-7.4A.9.9 0 0 0 8 4.6z"/></svg>';
  var REDO = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#F8EBC2" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4.5 12a7.5 7.5 0 1 0 2.4-5.5"/><path d="M4.2 3.6v3.6h3.6"/></svg>';
  var BK = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4.5 12a7.5 7.5 0 1 0 2.4-5.5"/><path d="M4.2 3.6v3.6h3.6"/></svg>';
  var BL = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 6h16M4 12h3.5M4 18h9"/><rect x="11" y="9" width="9" height="6" rx="1.6" fill="currentColor" stroke="none"/></svg>';
  var CSS = [
    '.lisw{padding-bottom:calc(16px + env(safe-area-inset-bottom))!important}',
    '.lisw .sw{display:flex;flex-direction:column;min-height:calc(100vh - 16px - env(safe-area-inset-bottom));min-height:calc(100svh - 16px - env(safe-area-inset-bottom))}',
    '.lisw .sw>*{flex:none}',
    '.lisw button{-webkit-tap-highlight-color:transparent;touch-action:manipulation}',
    /* 소리 카드 */
    /* 소리 판: 히즈북스 앱과 한 벌 — 새틴 초록 판(그림) · 아래에 가는 황동 한 줄 · 상아 단추(황동 테) · 초록 메달 */
    ':root{--l-cd:linear-gradient(135deg,#FFFEFB,#FCF9F0) #FDFAF4;--l-cs:0 0 0 1px #EBE3CD,2px 3px 6px -1px rgba(88,72,36,.11),6px 14px 28px -14px rgba(88,72,36,.24);--l-i:#174730;--l-q:#5F5D53}',
    'html.dk{--l-cd:#1B201D;--l-cs:inset 0 1px 0 rgba(242,236,223,.07),0 0 0 1px rgba(242,236,223,.08);--l-i:#F2ECDF;--l-q:#B9B3A5}',
    '.lisw .lsp{position:relative;isolation:isolate;display:grid;grid-template-columns:60px minmax(0,1fr) 44px;align-items:center;gap:16px;margin:0 0 16px;padding:14px 12px 14px 14px;border-radius:20px;color:#FFFBEE;box-shadow:0 1.5px 0 #B9985B,1px 4px 6px rgba(72,62,30,.20),4px 16px 26px -14px rgba(60,52,24,.50)}',
    '.lisw .lsp:before{content:"";position:absolute;left:0;right:0;top:0;bottom:0;z-index:-1;border-radius:20px;background:url(class-k3/p-g.webp) 0 0/100% 100% no-repeat #154B34;box-shadow:inset 0 1px 0 rgba(255,255,255,.24),inset 1px 0 0 rgba(255,255,255,.07)}',
    '.lisw .lpb{position:relative;width:60px;height:60px;margin:0;padding:0;border:0;border-radius:50%;background:rgba(0,22,13,.30);box-shadow:inset 0 2px 4px rgba(0,14,8,.5),0 .75px 0 rgba(255,255,255,.18);display:flex;align-items:center;justify-content:center;cursor:pointer}',
    '.lisw .lpb:before{content:"";position:absolute;left:-8px;top:-8px;width:76px;height:76px;background:url(class-k3/p-play.webp) 0 0/100% 100% no-repeat}',
    '.lisw .lpb svg{position:relative;display:block;width:23px;height:23px;filter:drop-shadow(0 .8px 0 rgba(255,255,255,.95))}',
    '.lisw .lpb:active:before{filter:brightness(.95)}',
    '.lisw .lpb:active svg{transform:translateY(1px)}',
    '.lisw .lpm{min-width:0;display:grid;grid-template-columns:minmax(0,1fr) auto;column-gap:10px;align-items:baseline}',
    '.lisw .lpm b{grid-column:1;grid-row:1;min-width:0;padding:0 0 2px;font-size:17px;line-height:24px;font-weight:600;letter-spacing:-.02em;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;text-shadow:0 1px 0 rgba(150,130,80,.50),0 2px 2px rgba(0,24,14,.34)}',
    '.lisw .lpm .lpk{grid-column:1/-1;grid-row:2}',
    '.lisw .lpt{grid-column:2;grid-row:1;font-size:13px;line-height:24px;color:rgba(250,244,226,.82);white-space:nowrap;font-variant-numeric:tabular-nums}',
    '.lisw .lpt span+span:before{content:"/";margin:0 4px;opacity:.6}',
    '.lisw .lpk{display:block;position:relative;height:28px;margin:0 8px -4px;cursor:pointer;touch-action:none;outline-offset:2px}',
    '.lisw .lpk:before{content:"";position:absolute;left:-8px;right:-8px;top:11px;height:6px;border-radius:3px;background:rgba(0,22,13,.46);box-shadow:inset 0 1px 2px rgba(0,12,7,.6),0 .75px 0 rgba(255,255,255,.16)}',
    '.lisw .lpk u{position:absolute;left:0;top:12px;height:4px;width:0;border-radius:2px;background:linear-gradient(180deg,#F6E9C4,#DCC28C 50%,#B9985B)}',
    '.lisw .lpk u:before{content:"";position:absolute;left:-7px;top:0;width:9px;height:4px;border-radius:2px 0 0 2px;background:inherit}',
    '.lisw .lpk u:after{content:"";position:absolute;right:-11px;top:-9px;width:22px;height:22px;background:url(class-k3/p-play.webp) 0 0/100% 100% no-repeat}',
    '.lisw .lrp{position:relative;width:44px;height:44px;margin:0;padding:0;border:0;border-radius:50%;background:none;display:flex;align-items:center;justify-content:center;cursor:pointer}',
    '.lisw .lrp:before{content:"";position:absolute;left:-8px;top:-8px;width:60px;height:60px;background:url(class-k3/p-knob.webp) 0 0/100% 100% no-repeat}',
    '.lisw .lrp svg{position:relative;display:block;width:21px;height:21px;filter:drop-shadow(0 1px 1px rgba(0,20,12,.45))}',
    '.lisw .lrp:active:before{filter:brightness(.90)}',
    '.lisw .lpb:focus-visible,.lisw .lrp:focus-visible,.lisw .lpk:focus-visible{outline:2px solid #E7D3A0;outline-offset:3px}',
    /* 문항 · 해설 그림 */
    '.lisw .sq.lq{display:block;min-height:0;height:auto;margin:0;padding:14px 12px;background:#fff!important;color:#1A1A18;text-align:left}',
    '.lisw .lq img{display:block;width:100%;max-width:400px;height:auto;margin:0;cursor:zoom-in}',
    '@media (max-width:380px){.wrap.lisw{padding-left:12px;padding-right:12px}.lisw .sq.lq{padding-left:10px;padding-right:10px}}',
    '.lisw .lq .lqt{margin:0;padding:18px 4px;font-size:16px;line-height:24px;text-align:center;color:#57534A}',
    '.lisw .lq .lqt b{display:block;font-size:28px;line-height:36px;font-weight:700;color:#1A1A18}',
    '.lisw .lq .lqh{display:flex;align-items:baseline;gap:8px;margin:0 2px 8px;font-size:14px;line-height:20px;font-weight:600;color:#14532D}',
    '.lisw .lq .lqh span{min-width:0;font-weight:400;color:#57534A}',
    '.lisw .lq .lqh em{flex:none;margin-left:auto;font-style:normal;font-weight:400;color:#57534A}',
    '.lisw .lq .lqh em.no{font-weight:600;color:#8E2F17}',
    '.lqre{display:block;width:100%;min-height:96px;margin:0;padding:12px 14px;border:0;background:none;font:inherit;font-size:15px;line-height:24px;color:#57534A;text-align:center;cursor:pointer}',
    '.lqre u{display:block;font-weight:600;color:#14532D;text-underline-offset:3px}',
    '.lisd .lqre{min-height:160px;margin:0 0 8px;background:#17352A;color:#F3F1EA}',
    '.lisd .lqre u{color:#E7D3A0}',
    /* 1~5 */
    /* 1~5: 둥근 상아 단추 다섯 · 고르면 초록 메달로 들어감 */
    '.lisw .a5{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:0;justify-items:center;margin:16px 0 0}',
    ':root:root .lisw .a5 .sopt.sopt{position:relative;box-sizing:border-box;width:56px;height:56px;min-height:56px;margin:0!important;padding:0!important;border:0!important;border-radius:50%!important;background:none!important;box-shadow:none!important;display:flex;align-items:center;justify-content:center;color:#174730!important;text-align:center;opacity:1}',
    ':root:root:root:root:root:root .lisw .a5 .sopt.pk.pk,:root:root:root:root:root:root .lisw .a5 .sopt.ok.ok,:root:root:root:root:root:root .lisw .a5 .sopt.no.no{background:none!important;box-shadow:none!important;border:0!important}',
    '.lisw .a5 .sopt:before{content:"";position:absolute;left:-6px;top:-6px;width:68px;height:68px;background:url(class-k3/p-a0.webp) 0 0/100% 100% no-repeat}',
    '.lisw .a5 .sopt .cn{position:relative;display:block;font-size:21px;line-height:26px;font-weight:600;font-variant-numeric:tabular-nums}',
    '.lisw .a5 .sopt.pk:before,.lisw .a5 .sopt.ok:before{background-image:url(class-k3/p-a1.webp)}',
    ':root .lisw .a5 .sopt.pk .cn,:root .lisw .a5 .sopt.ok .cn{color:#FFFBEE;text-shadow:0 1px 0 rgba(150,130,80,.45),0 1.5px 2px rgba(0,24,14,.40)}',
    '.lisw .a5 .sopt:active:before{filter:brightness(.95)}',
    '.lisw .a5 .sopt.no:before{opacity:.55}',
    '.lisw .a5 .sopt.no .cn{opacity:.55}',
    'html.dk .lisw .a5 .sopt.no:before{left:4px;top:4px;width:48px;height:48px;border-radius:50%;background:none;box-shadow:inset 0 0 0 1px rgba(231,211,160,.30);opacity:1}',
    ':root.dk:root .lisw .a5 .sopt.no .cn{color:#A9B3AA;opacity:1}',
    '.lisw .a5 .sopt small{position:absolute;right:-3px;top:-3px;width:20px;height:20px;border-radius:50%;background:#FFFEFB;box-shadow:0 0 0 .75px rgba(157,129,72,.62),0 1px 2px rgba(72,56,24,.24);display:flex;align-items:center;justify-content:center;line-height:0;color:#1B6A43}',
    '.lisw .a5 .sopt.no small{color:#B4233F}',
    '.lisw .a5 .sopt small svg{width:12px;height:12px}',
    '.lisw .a5 .sopt:focus-visible{outline:2px solid #174730;outline-offset:2px}',
    /* 문항 칸: 상아 판 한 장 · 지금 문항만 초록 */
    '.lisw .n6{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:2px;margin:16px 0 0;padding:6px;border-radius:20px;background:var(--l-cd);box-shadow:var(--l-cs)}',
    ':root:root:root:root:root:root:root:root:root .lisw .n6 button{min-width:0;height:44px;margin:0;padding:0;border:0!important;border-radius:12px;background:none;box-shadow:none;display:flex;align-items:center;justify-content:center;gap:5px;font:inherit;font-size:15px;color:var(--l-q);font-variant-numeric:tabular-nums;cursor:pointer}',
    '.lisw .n6 button b{flex:none;width:20px;height:20px;border-radius:50%;box-shadow:inset 0 0 0 1px currentColor;display:flex;align-items:center;justify-content:center;font-size:12px;line-height:20px;font-weight:600;color:var(--l-i)}',
    ':root:root:root:root:root:root:root:root:root .lisw .n6 button.on,.lisw .n6 button.on b{color:#FFFBEE}',
    ':root:root:root:root:root:root:root:root:root .lisw .n6 button.on{background:linear-gradient(180deg,#1C4D36 0,#194C34 15%,#184932 46%,#174730 72%,#16432D 92%,#153F2A);box-shadow:inset 0 .5px 0 rgba(255,255,255,.18),0 1px 2px rgba(60,50,20,.30),1px 3px 6px -1px rgba(60,50,20,.26);font-weight:600}',
    '@media (min-width:381px){.lisw .n6.n7{grid-template-columns:repeat(7,minmax(0,1fr))}.lisw .n6.n7 button{gap:3px}}',
    ':root:root:root:root:root:root:root:root:root .lisw .n6.r button{height:52px;font-size:16px;color:var(--ink)}',
    '.lisw .n6.r button svg{flex:none;color:var(--gT)}',
    ':root:root:root:root:root:root:root:root:root .lisw .n6.r button.x{background:none;box-shadow:inset 0 0 0 1px rgba(180,35,63,.34);color:#A81F3A;font-weight:600}',
    ':root:root:root:root:root:root:root:root:root.dk .lisw .n6.r button.x{box-shadow:inset 0 0 0 1px rgba(240,140,159,.42);color:#F2A3B2}',
    '.lisw .n6.r button.x svg{color:currentColor}',
    '@media (max-width:360px){.lisw .n6 button{gap:3px;font-size:14px}.lisw .n6 button b{width:19px;height:19px;line-height:19px}.lisw .lsp{gap:12px;padding:12px 10px 12px 12px}.lisw .lpt span+span{display:none}}',
    /* 채점한 뒤 */
    '.lisw .sq.big{display:block;min-height:0;height:auto;margin:0;padding:18px 12px;text-align:center}',
    '.lisw .big b{display:block;font-size:52px;line-height:60px;font-weight:700;letter-spacing:-.02em;font-variant-numeric:tabular-nums;color:var(--ink)}',
    '.lisw .big b em{font-style:normal;font-weight:500;font-size:30px;color:var(--ink2);letter-spacing:0}',
    '.lisw .big span{display:block;margin-top:4px;font-size:16px;line-height:24px;color:var(--ink2)}',
    '.lisw .wl{margin:14px 0 0;padding:0 14px;border-radius:14px;background:var(--card);box-shadow:inset 0 0 0 1px var(--edge)}',
    '.lisw .wl button{display:flex;align-items:center;gap:10px;width:100%;min-height:52px;margin:0;padding:0;border:0;border-top:1px solid var(--line);background:none;font:inherit;font-size:16px;line-height:22px;color:var(--ink);text-align:left;cursor:pointer}',
    '.lisw .wl button:first-child{border-top:0}',
    '.lisw .wl b{flex:none;min-width:36px;font-weight:600;font-variant-numeric:tabular-nums}',
    '.lisw .wl span{min-width:0}',
    '.lisw .wl em{flex:none;margin-left:auto;font-style:normal;font-size:14px;color:var(--ink2);display:inline-flex;align-items:center;gap:4px}',
    '.lisw .wl em.ok{font-weight:600;color:var(--gT)}',
    '.lisw .okl{display:flex;align-items:center;gap:7px;margin:14px 2px 10px;font-size:17px;line-height:24px;font-weight:600;color:var(--gT)}',
    '.lisw .okl.no{color:var(--ink)}',
    '.lisw .lxs>.sq{margin-top:12px}',
    /* 채점한 뒤의 소리 막대(화면 맨 아래에 붙음) · 해설 속 문장 */
    '.lisw.lb{padding-bottom:calc(124px + env(safe-area-inset-bottom))!important}',
    '.lisw.lb .sw{min-height:0}',
    '.lisw .lbar{position:fixed;left:0;right:0;bottom:0;z-index:20;box-sizing:border-box;margin:0;padding:2px max(12px,env(safe-area-inset-right)) calc(10px + env(safe-area-inset-bottom)) max(12px,env(safe-area-inset-left));border-radius:18px 18px 0 0;background:#0D241A;color:#F3EFE0;box-shadow:0 -1px 0 rgba(255,255,255,.08),0 -8px 24px rgba(13,36,26,.22)}',
    '.lisw .lbt,.lisw .lbr{display:flex;align-items:center;max-width:480px;margin:0 auto}',
    '.lisw .lbt{gap:10px;height:32px;font-size:12px;line-height:16px;color:#C9D4CB;font-variant-numeric:tabular-nums}',
    '.lisw .lbt>span{flex:none;min-width:26px}',
    '.lisw .lbt>span:last-child{text-align:right}',
    '.lisw .lbt .lpk{flex:1 1 auto;height:32px}',
    '.lisw .lbt .lpk:before,.lisw .lbt .lpk u{top:14px}',
    '.lisw .lbt .lpk u:after{content:"";position:absolute;right:-6px;top:-4px;width:12px;height:12px;border-radius:50%;background:#E7D3A0}',
    '.lisw .lbr{gap:2px}',
    '.lisw .lbr .lpb{flex:none;width:52px;height:52px;margin-right:4px}',
    '.lisw .lbar.nx .lpb{background:#17352A;box-shadow:inset 0 0 0 1.5px #E7D3A0}',   /* «다음» 이 나오면 채운 단추는 «다음» 하나만 */
    '.lisw .lbar.nx .lpb svg{fill:#E7D3A0}',
    '.lisw .lbb{flex:none;box-sizing:border-box;min-width:54px;height:52px;margin:0;padding:0 2px;border:0;border-radius:12px;background:none;color:#DCE4DC;font:inherit;font-size:12px;line-height:16px;text-align:center;white-space:nowrap;cursor:pointer}',
    '.lisw .lbb i{display:flex;align-items:center;justify-content:center;height:22px;margin:0 0 2px;font-style:normal;font-size:16px;line-height:22px;font-weight:600;font-variant-numeric:tabular-nums}',
    '.lisw .lbb:active{background:#21463A}',
    '.lisw .lbb[hidden]{display:none}',
    '.lisw .lbb.on{color:#E7D3A0;background:#17352A}',
    '.lisw .lbg{flex:1 1 auto;min-width:0;margin-left:6px;text-align:right;font-size:14px;line-height:19px;color:#C9D4CB}',
    '.lisw .lbg.no{color:#F2B8A2}',
    '.lisw .lbn{flex:1 1 auto;box-sizing:border-box;min-width:0;max-width:220px;height:48px;margin:0 0 0 auto;padding:0 6px;border:0;border-radius:14px;background:#E7D3A0;color:#0D241A;font:inherit;font-size:16px;line-height:22px;font-weight:600;white-space:nowrap;cursor:pointer;box-shadow:inset 0 1px 0 rgba(255,255,255,.55)}',
    '.lisw .lbn:active{background:#D8C38D}',
    '.lisw .lbx{flex:1 1 auto;min-width:0;height:52px;margin:0 0 0 auto;padding:0 4px;border:0;background:none;color:#F3EFE0;font:inherit;font-size:16px;line-height:22px;font-weight:600;text-align:right;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;cursor:pointer}',
    '.lisw .lbb:focus-visible,.lisw .lbn:focus-visible,.lisw .lbx:focus-visible{outline:2px solid #E7D3A0;outline-offset:2px}',
    '.lisw .lbx small{display:block;font-size:12px;line-height:16px;font-weight:400;color:#C9D4CB;overflow:hidden;text-overflow:ellipsis}',
    '.lisw .lq .lxh{margin:-4px 2px 8px;font-size:14px;line-height:20px;color:#57534A}',
    '.lisw .cq{display:inline-flex;align-items:center;justify-content:center;width:20px;height:20px;margin:0 1px;border-radius:50%;box-shadow:inset 0 0 0 1px currentColor;font-style:normal;font-size:12px;line-height:20px;font-weight:600;letter-spacing:0;vertical-align:-.5px}',
    '.lisw .lxt{margin:0 2px 12px;font-size:14px;line-height:20px;color:var(--ink2)}',
    '.lisw .lxp{position:relative;max-width:400px;margin:0}',
    '.lisw .lxp.s img{cursor:pointer}',
    '.lisw .lxp i,.lisw .lxp .lbk{position:absolute;box-sizing:border-box;margin:0;padding:0}',
    '.lisw .lxp i{border-radius:4px;background:#CFE8D6;mix-blend-mode:multiply;pointer-events:none}',
    '.lisw .lxp .lbk{z-index:1;border:0;border-bottom:2px solid #14532D;border-radius:4px 4px 0 0;background:#EDEFE6;cursor:pointer}',
    '.lisw .lxp .lbk:after{content:"";position:absolute;left:-3px;right:-3px;top:-4px;bottom:-4px}',
    '.lisw .lxp .lbk.on{border-radius:0;background:none;pointer-events:none}',
    '.lisw .lxp .lbk:focus-visible{outline:2px solid #14532D;outline-offset:1px}',
    '.lisw .lxp .lqre~i,.lisw .lxp .lqre~.lbk{display:none}',
    '@media (max-width:374px){.lisw .lbar{padding-left:max(10px,env(safe-area-inset-left));padding-right:max(10px,env(safe-area-inset-right))}.lisw .lbr{gap:0}.lisw .lbb{min-width:50px}.lisw .lbr .lpb{width:48px;height:48px}.lisw .lbn{padding:0 4px;font-size:15px}}',
    /* 맨 아래 */
    '.lisw .sw>.ft{margin-top:auto;padding-top:16px}',
    '.lisw .sw>.ft.up{margin:12px 0 0;padding:0;scroll-margin-bottom:calc(10px + env(safe-area-inset-bottom))}',   /* 푸는 동안 = ①~⑤ 바로 아래(맨 아래는 문항이 길면 화면 밖) */
    '.lisw .ft.up+.n6{margin-top:12px}',
    '.lisw .ft .btn-fill{width:100%;margin:0}',
    '.lisw .ft.up .off,.lisw .ft.up .btn-fill{height:52px;min-height:52px;padding:0 12px}',   /* 글자 칸 ↔ 단추가 바뀌어도 아래가 안 움직임 */
    '.lisw .ft .off{display:flex;align-items:center;justify-content:center;box-sizing:border-box;width:100%;min-height:52px;margin:0;padding:0 12px;border:0;border-radius:14px;background:var(--fill);color:var(--ink2);font:inherit;font-size:16px;font-weight:600}',
    '.lisw .ft button.off{cursor:pointer}',
    '.lisw .ft .lsh{margin:0 0 8px;text-align:center;font-size:14px;line-height:20px;color:var(--ink2)}',
    ':root .lisw .ft .absln{width:100%;min-height:52px;margin-top:10px}',
    '.lisw .ft .err{min-height:0;margin:0 0 10px;text-align:center}',
    '.lisw .ft .err:empty{display:none}',
    /* 문서 */
    '.lisd{min-height:100vh;min-height:100svh;padding-bottom:env(safe-area-inset-bottom);color:#F3F1EA}',
    '.lisd .ldh{position:sticky;top:0;z-index:2;display:flex;align-items:center;gap:10px;min-height:56px;padding:env(safe-area-inset-top) max(16px,env(safe-area-inset-right)) 0 max(16px,env(safe-area-inset-left));background:#0D241A;box-shadow:0 1px 0 rgba(255,255,255,.08)}',
    '.lisd .ldh .backb{color:#F3F1EA}',
    '.lisd .ldt{flex:1 1 auto;min-width:0}',
    '.lisd .ldt span{display:block;font-size:12px;line-height:16px;font-weight:600;color:#B9C2BB}',
    '.lisd .ldt h1{margin:0;font-size:17px;line-height:22px;font-weight:700;color:#F3F1EA;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}',
    '.lisd .lds{flex:none;display:inline-flex;align-items:center;min-height:44px;padding:0 4px 0 12px;color:#E7D3A0;font-size:16px;font-weight:600;text-decoration:none}',
    '.lisd .ldn{margin:0;padding:10px 16px;font-size:14px;line-height:20px;color:#D9E0DA;background:#17352A}',
    '.lisd .ldn:empty{display:none}',
    '.lisd .ldp{max-width:900px;margin:0 auto}',
    '.lisd .ldp img{display:block;width:100%;height:auto;margin:0 0 8px;background:#fff;color:#57534A;font-size:14px;cursor:zoom-in}',
    '.lisd .ldm{max-width:420px;margin:0 auto;padding:18vh 24px 0;text-align:center;font-size:16px;line-height:24px}',
    '.lisd .ldm .btn-fill{margin:20px 0 0}',
    '.lisd .ldm .stxt{color:#E7D3A0}',
    /* 크게 보기 */
    '.lisz{position:fixed;left:0;top:0;right:0;bottom:0;z-index:90;background:#fff}',
    '.lisz .lzs{position:absolute;left:0;top:0;right:0;bottom:0;overflow:auto;-webkit-overflow-scrolling:touch;overscroll-behavior:contain;padding:env(safe-area-inset-top) 0 calc(84px + env(safe-area-inset-bottom))}',
    '.lisz img{display:block;max-width:none;margin:0 auto;cursor:zoom-out}',
    '.lisz .lzx{position:absolute;left:50%;bottom:calc(18px + env(safe-area-inset-bottom));transform:translateX(-50%);min-width:112px;min-height:48px;margin:0;padding:0 22px;border:0;border-radius:24px;background:#0B3D2E;color:#fff;font:inherit;font-size:16px;font-weight:600;box-shadow:0 6px 18px rgba(0,0,0,.28);cursor:pointer}',
    /* 종이 · 단추 · 아래 막대도 같은 재료 */
    '.lisw .sq.lq.lq{border-radius:20px;padding:16px 14px;background:var(--w3-c,#FDFAF4)!important;box-shadow:0 0 0 1px #EBE3CD,var(--w3-cs,none)!important;border:0!important}',
    '.lisw .lq img{mix-blend-mode:multiply}',
    '.lisw .ft .btn-fill{border-radius:26px}',
    '.lisw .ft .off.off{border-radius:26px;background:none;box-shadow:none;font-weight:400;font-size:15px;color:var(--l-q)}',
    '.lisw .lbar{border-radius:20px 20px 0 0;background:url(class-k3/p-g.webp) 0 0/100% 100% no-repeat #154B34;box-shadow:0 -1.5px 0 #C2A266,0 -8px 24px rgba(60,52,24,.24)}',
    '.lisw .lbt .lpk{margin:0 6px}',
    '.lisw .lbt .lpk:before{top:13px}',
    '.lisw .lbt .lpk u{top:14px}',
    '.lisw .lbt .lpk u:after{right:-11px;top:-9px;width:22px;height:22px;border-radius:0;background:url(class-k3/p-play.webp) 0 0/100% 100% no-repeat}',
    '.lisw .lbr .lpb:before{left:-7px;top:-7px;width:66px;height:66px}',
    '.lisw .lbar.nx .lpb{background:none;box-shadow:none}',
    '.lisw .lbar.nx .lpb:before{left:-10px;top:-10px;width:72px;height:72px;background-image:url(class-k3/p-knob.webp)}',
    '.lisw .lbar.nx .lpb svg{fill:#F8EBC2;filter:drop-shadow(0 1px 1px rgba(0,20,12,.45))}',
    '.lisw .lbn{border-radius:24px;background:linear-gradient(180deg,#FFFDF6,#F4EBD2);color:#174730;box-shadow:inset 0 .5px 0 #fff,0 0 0 .75px rgba(206,178,122,.95),1px 2px 4px rgba(0,18,10,.34)}',
    '.lisw .lbn:active{background:#F1E8D0}',
    '.lisw .lbb:active,.lisw .lbb.on{background:rgba(0,22,13,.30)}',
    /* 자료(문서 · 사진) 머리 = 첫 화면 띠와 같은 초록 판 · 상아 단추 둘 */
    '.lisd .ldh{gap:12px;min-height:58px;background:url(class-k3/p-g.webp) 0 0/100% 100% no-repeat #154B34;box-shadow:inset 0 1px 0 rgba(255,255,255,.18),0 1.25px 0 #C2A266,0 6px 14px rgba(0,8,5,.34)}',
    ':root .lisd .ldh .backb.backb{color:#174730}',
    '.lisd .ldt span{color:rgba(250,244,226,.82);font-weight:400}',
    '.lisd .ldt h1{font-weight:600;letter-spacing:-.02em;color:#FFFBEE;text-shadow:0 1px 0 rgba(150,130,80,.45),0 1.5px 2px rgba(0,24,14,.34)}',
    '.lisd .lds{position:relative;isolation:isolate;min-height:44px;padding:0 15px;color:#174730;font-size:15px;font-weight:600}',
    '.lisd .lds:before{content:"";position:absolute;z-index:-1;left:0;right:0;top:5px;bottom:5px;border-radius:17px;background:linear-gradient(180deg,#FFFEF9,#FAF4E2);box-shadow:inset 0 1px 0 #fff,0 0 0 1.25px #C2A266,1px 2px 4px 1px rgba(0,16,9,.34)}',
    '.lisd .lds:active:before{background:#F3EBD6}',
    '@media (prefers-reduced-motion:reduce){.lisw .lpb,.lisw .lpk u{transition:none}}',
    ':root:root:root:root:root:root:root:root:root .lisw .n6.r button{display:grid;grid-template-columns:20px 16px;gap:6px;align-items:center;justify-content:center;justify-items:end}',
    '.lisw .n6.r button svg{justify-self:start}',
    ':root:root .lisw .ft .absln{justify-content:center;min-height:48px;margin-top:6px;border-top:0;color:#174730;font-size:16px;font-weight:600}',
    ':root:not(#_) .lisw .ft .absln:after{display:none}',
    ':root:root.dk .lisw .ft .absln{color:#E7D3A0}',
    '.lisw .wl button:after{content:"";flex:none;width:18px;height:18px;margin:0 -4px 0 -2px;background:url("data:image/svg+xml,%3Csvg xmlns=%27http://www.w3.org/2000/svg%27 viewBox=%270 0 24 24%27 fill=%27none%27 stroke=%27%236E6D63%27 stroke-width=%272%27 stroke-linecap=%27round%27 stroke-linejoin=%27round%27%3E%3Cpath d=%27M9 5l7 7-7 7%27/%3E%3C/svg%3E") center/18px 18px no-repeat}'
  ].join('\n');
  function css() {
    var s;
    if (D.getElementById('lisCss')) return;
    s = D.createElement('style'); s.id = 'lisCss'; s.textContent = CSS;
    D.head.appendChild(s);
  }

  /* ------------------------------------------------------------ 작은 것 */
  function $(id) { return D.getElementById(id); }
  function p2(n) { return (n < 10 ? '0' : '') + n; }
  function mmss(t) { t = Math.max(0, Math.floor(+t || 0)); return Math.floor(t / 60) + ':' + p2(t % 60); }
  function isArr(a) { return Object.prototype.toString.call(a) === '[object Array]'; }
  function esc(s) { return X.o.esc(s); }
  function zero(n) { var a = [], i; for (i = 0; i < n; i += 1) a.push(0); return a; }
  function count(a) { var n = 0, i; for (i = 0; i < a.length; i += 1) { if (a[i]) n += 1; } return n; }
  /* «2026년 10월 고1» → «10월 고1 듣기»(좁은 머리) */
  function shortT(t) { return lisT(String(t || '').replace(/^\d{4}년\s*/, '')); }
  function lisT(t) { t = String(t || ''); return /듣기(평가)?$/.test(t) ? t : t + ' 듣기'; }
  function xn() { return /듣기평가$/.test(String(X.r && X.r.title || '')) ? '대본' : '해설'; }   /* 중학 듣기평가 = 해설 없이 영어 대본만 있음 */
  function same(i, j) { return i >= 0 && j >= 0 && X.at[i] === X.at[j]; }   /* 16 · 17번 = 한 글 */
  function nm(i) {
    var a = i, b = i;
    while (a > 0 && same(a - 1, i)) a -= 1;
    while (b < X.n - 1 && same(b + 1, i)) b += 1;
    return a === b ? (i + 1) + '번' : (a + 1) + ' · ' + (b + 1) + '번';
  }
  function itemAt(t) {
    var i, k = 0;
    for (i = 0; i < X.n; i += 1) { if (X.at[i] <= t + 0.05) k = i; }
    while (k > 0 && same(k - 1, k)) k -= 1;
    return k;
  }
  function endOf(i) {
    var j, x = X.xs && X.xs[i];
    x = x && x[2];
    if (x && x.z > X.at[i]) return x.z;   /* 중학 듣기평가 = 문항 뒤 음악은 빼고 */
    for (j = i + 1; j < X.n; j += 1) { if (X.at[j] > X.at[i]) return X.at[j] - 0.4; }
    return X.dur;
  }
  /* 해설 그림의 셋째 칸 {s: [[시작 초, 끝 초, [x0, y0, x1, y1](줄마다)…]…], b: 가릴 낱말 [[문장, x0, y0, x1, y1]…], z: 문항이 끝나는 초(있을 때만)} = 이 PC 가 대본을 소리에 맞춰 둔 것(없는 시험지는 전 그대로) */
  function sy(k) { var x = X.xs && X.xs[k]; x = x && x[2]; return x && isArr(x.s) && x.s.length ? x : null; }
  function kk() { return X.v === 'rt' ? X.rt.a[X.rt.i] : X.v === 'xs' ? X.xk : X.cur; }
  function a0(k) { var s = sy(k); return s ? Math.max(X.at[k], s.s[0][0] - 0.15) : X.at[k]; }   /* 다시 들을 때 = 우리말 안내를 건너뛰고 영어부터 */
  function e1(k) { var s = sy(k); return s ? Math.min(endOf(k), s.s[s.s.length - 1][1] + 0.4) : endOf(k); }
  function sAt(k, t) {   /* t 초에 들리는 문장 · 없으면 -1 */
    var s = sy(k), i, r = -1;
    if (!s || t > e1(k) + 0.6) return -1;
    for (i = 0; i < s.s.length; i += 1) { if (s.s[i][0] <= t + 0.06) r = i; }
    return r;
  }
  function cq(v) { return '<i class="cq">' + (+v || '') + '</i>'; }   /* 답 = 시험지처럼 동그라미 숫자(문항 번호와 헷갈리지 않게) · 앱 글꼴에 ④⑤ 가 없어 동그라미는 CSS 로 그림(번호 칸과 같은 모양) */
  function cn(v) { return '<b class="cn">' + v + '</b>'; }
  function wrong() { var a = [], i; for (i = 0; i < X.n; i += 1) { if (X.pick[i] !== X.ans[i]) a.push(i); } return a; }
  function fixed(i) { return !!X.fix[i] && X.fix[i] === X.ans[i]; }
  function pth(k, i) { return X.r.aud + '/' + (k === 'a' ? 'a.m4a' : k + p2(i + 1) + '.webp'); }
  function smooth(top) { try { w.scrollTo(0, Math.max(0, top)); } catch (e) { /* 없음 */ } }

  /* ------------------------------------------------------------ 이 기기에 남기기 */
  function who(o) { var s = String((o || X.o).key || ''), h = 5381, i; for (i = 0; i < s.length; i += 1) h = ((h * 33) ^ s.charCodeAt(i)) >>> 0; return h.toString(36); }
  function lget() {
    var a = X.o.api.lsGet(LS0, null), m = a && a[who()];
    m = m && m[X.id];
    return m && isArr(m.p) && m.p.length === X.n ? m : null;
  }
  /* c = 아직 서버에 못 보낸 문항(1) = 다시 열면 이 기기의 것이 이김 · 채점한 뒤 = f 다시 고른 것(못 보낸 것이 있을 때만 남김) */
  function lput() {
    var a = X.o.api.lsGet(LS0, null), h = who(), m, k, old = '', n = 0, c = '';
    if (!a || typeof a !== 'object' || isArr(a)) a = {};
    m = a[h] && typeof a[h] === 'object' ? a[h] : (a[h] = {});
    for (k = 0; k < X.n; k += 1) c += X.c[k] ? '1' : '0';
    X.lat = Date.now();
    if (X.g && c.indexOf('1') < 0) delete m[X.id];
    else { m[X.id] = { p: X.pick, s: seenS(), t: X.hr ? Math.floor(X.t || 0) : 0, at: X.lat, c: c }; if (X.g) m[X.id].f = X.fix; }
    for (k in m) { if (Object.prototype.hasOwnProperty.call(m, k)) { n += 1; if (!old || (+m[k].at || 0) < (+m[old].at || 0)) old = k; } }
    if (n > 6) delete m[old];
    for (k in a) {   /* 옛 열쇠의 것(2주) = 지움 */
      if (!Object.prototype.hasOwnProperty.call(a, k) || k === h) continue;
      n = 0;
      for (old in a[k]) { if (Object.prototype.hasOwnProperty.call(a[k], old)) n = Math.max(n, +(a[k][old] || {}).at || 0); }
      if (Date.now() - n > 1209600000) delete a[k];
    }
    X.o.api.lsSet(LS0, a);
  }
  function lok(me, at) {   /* 화면을 닫은 뒤에 저장이 끝남 = 못 보낸 표시를 지움 */
    var a = me.o.api.lsGet(LS0, null), m = a && a[who(me.o)], l = m && m[me.id];
    if (!l || l.at !== at) return;
    if (me.g) delete m[me.id]; else l.c = '';
    me.o.api.lsSet(LS0, a);
  }

  /* ------------------------------------------------------------ 저장 */
  function seenS() { var s = '', i, n = Math.ceil(X.dur / 10); for (i = 0; i < n; i += 1) s += X.seen[i] ? '1' : '0'; return s; }
  function meNow() {   /* 목록 타일이 바로 바뀌게(서버 답과 같은 꼴) */
    var m = { p: count(X.pick), g: X.g, hs: 10 * count(X.seen) }, b, i;
    if (X.g) { b = wrong(); m.bad = []; m.fx = 0; for (i = 0; i < b.length; i += 1) { m.bad.push(b[i] + 1); if (fixed(b[i])) m.fx += 1; } m.ok = X.n - b.length; }
    return m;
  }
  function mk(i) { X.c[i] = X.cv += 1; }   /* 이 기기에서 바꿈 · 아직 못 보냄 */
  function mine(a) { var b = [], i; for (i = 0; i < X.n; i += 1) b.push(X.c[i] ? a[i] : 0); return b; }
  function dirty(ms) {
    X.d = true;
    lput();
    if (X.tm) clearTimeout(X.tm);
    X.tm = setTimeout(function () { if (X) { X.tm = 0; save(false); } }, ms || 2000);
  }
  /* 바꾼 문항만 보냄(0 = 서버에 있는 것 그대로) = 두 기기로 풀어도 옛 화면이 새 답을 지우지 않음 */
  function save(keep) {
    var me = X, b, v, at, q;
    if (!X || X.k !== 'lis' || !X.d || !X.r || X.busy) return;
    if (X.fl && !keep) return;   /* 앞 저장이 끝나면 이어서 */
    if (X.tm) { clearTimeout(X.tm); X.tm = 0; }
    X.d = false; X.sat = Date.now();
    v = X.cv; at = X.lat; q = X.sq += 1; X.fl += 1;
    b = { seen: seenS() };
    if (X.g) b.fix = mine(X.fix); else b.pick = mine(X.pick);
    me.o.on.me(me.id, meNow());
    me.o.api.lisSave(me.o.key, me.id, b, keep ? { keepalive: true } : undefined).then(function (r) {
      var i, a, s, ch = false;
      me.fl -= 1;
      if (r && r.ok) {
        me.o.on.me(me.id, r.me);
        if (X !== me) { lok(me, at); return; }
        for (i = 0; i < me.n; i += 1) { if (me.c[i] && me.c[i] <= v) me.c[i] = 0; }
        if (!me.g && r.me && r.me.g) { if (!me.busy) graded(r); return; }   /* 다른 기기에서 벌써 채점함 */
        a = me.g ? me.fix : me.pick; s = me.g ? r.fix : r.pick;
        if (q === me.sq && isArr(s) && s.length === me.n) {   /* 다른 기기에서 고른 것도 이 화면에 */
          for (i = 0; i < me.n; i += 1) { if (!me.c[i] && s[i] && s[i] !== a[i]) { a[i] = s[i]; ch = true; } }
          if (ch && me.v === 'q') { pA(); pN(); pFt(); pHd(); }
        }
        lput();
        if (me.d && !me.tm) dirty(300);
        return;
      }
      if (X !== me) return;
      if (r && (r.err === 'key' || r.err === 'consent')) { me.o.on.gone(r); return; }
      if (r && r.err === 'none') return;   /* 숨긴 듣기 = 더 저장하지 않음 */
      dirty(15000);   /* 끊김 = 15초 뒤 다시(이 기기에는 남아 있음) */
    });
  }

  /* ------------------------------------------------------------ 주소 받기 · 그림 */
  function sign(list) {   /* → 받은 수(0 = 못 받음) */
    var me = X, bk = me.k === 'doc' ? 'lec-doc' : 'lec-aud';
    return me.o.api.fileUrls(bk, list, me.o.key).then(function (m) {
      var k, n = 0;
      if (X !== me || !m) return 0;
      for (k in m) { if (Object.prototype.hasOwnProperty.call(m, k) && m[k]) { me.url[k] = m[k]; n += 1; } }
      return n;
    });
  }
  function listOf(k, sz) { var a = [], i; for (i = 0; i < X.n; i += 1) { if (sz && sz[i]) a.push(pth(k, i)); } return a; }
  /* 그림 하나(한 번 만든 것을 옮겨 붙임 = 번호를 오갈 때 번쩍이지 않음) · k = q 문항 · x 해설 */
  function pic(k, i) {
    var sz = k === 'q' ? X.qs[i] : X.xs[i], id = k + i, im;
    if (!sz) return null;
    if (X.im[id]) { if (X.im[id].rt === 2) reimg(X.im[id]); return X.im[id]; }
    im = X.im[id] = new w.Image();
    im.alt = (i + 1) + '번 ' + (k === 'q' ? '문항' : xn());
    im.width = +sz[0] || 780; im.height = +sz[1] || 400;
    im.setAttribute('data-l', 'z'); im.setAttribute('data-p', pth(k, i));
    guard(im);
    if (X.url[pth(k, i)]) im.src = X.url[pth(k, i)]; else broke(im);
    return im;
  }
  /* 못 받은 그림(끊김 · 6시간 지난 주소): 한 번은 저절로 주소를 새로 받고, 그래도 안 되면 그 자리에 «다시 불러오기» */
  function guard(im) {
    var me = X;
    im.onload = function () { im.rt = 0; };
    im.onerror = function () { if (X === me) broke(im); };
    return im;
  }
  function broke(im) {
    var me = X, p = im.getAttribute('data-p'), b;
    if (!im.rt) {
      im.rt = 1;
      sign([p]).then(function () { if (X !== me) return; if (me.url[p]) im.src = me.url[p]; else broke(im); });
      return;
    }
    im.rt = 2;   /* 아직 안 보이는 그림 = 보일 때 다시(pic) */
    if (!im.parentNode) return;
    b = D.createElement('button');
    b.type = 'button'; b.className = 'lqre'; b.setAttribute('data-l', 'img');
    b.innerHTML = '그림을 불러오지 못했어요<u>다시 불러오기</u>';
    b.im = im;
    im.parentNode.replaceChild(b, im);
  }
  function reimg(im) { im.rt = 0; broke(im); }
  function pre(i) {   /* 다음 두 문항 → 천천히 나머지 */
    var j;
    for (j = i; j < Math.min(X.n, i + 3); j += 1) pic('q', j);
    if (X.pr) return;
    X.pr = 1;
    var me = X, k = 0;
    (function go() {
      setTimeout(function () { if (X !== me || me.v !== 'q') { me.pr = 0; return; } while (k < me.n && me.im['q' + k]) k += 1; if (k < me.n) { if (!pic('q', k)) k += 1; go(); } }, 700);
    })();
  }

  /* ------------------------------------------------------------ 소리 */
  function au() {
    var a = X.au, me = X;
    if (a) return a;
    a = X.au = new w.Audio();
    a.preload = 'metadata';
    function on(ev, fn) { a.addEventListener(ev, function () { if (X === me && me.au === a) fn(); }); }
    on('loadedmetadata', function () { if (me.want != null) { try { a.currentTime = me.want; } catch (e) { /* 없음 */ } me.want = null; } });
    on('timeupdate', tick);
    on('seeked', function () { me.last = -1; tick(); });
    on('playing', function () { me.wait = false; me.ntry = 0; rate(); pPl(); wake(true); });
    on('waiting', function () { me.wait = true; setTimeout(function () { if (X === me && me.wait) pPl(); }, 600); });
    on('pause', function () { me.last = -1; me.wait = false; pPl(); wake(false); if (me.v !== 'load') { if (me.sd) { me.sd = false; dirty(1000); } } });
    on('ended', function () { me.last = -1; me.wait = false; me.from = me.v === 'q' ? me.cur : null; pPl(); wake(false); });
    on('error', function () {   /* 주소가 오래됨(6시간) · 끊김 → 한 번 다시 받아 그 자리에서 이어 냄 */
      var go = me.go;
      if (!a.getAttribute('src')) return;
      me.wait = false;
      if (me.ntry || Date.now() - me.nat < 20000) { me.ntry = 1; pause(); me.msg = '소리를 불러오지 못했어요. 연결을 확인하고 다시 눌러 주세요.'; pPl(); pFt(); return; }
      me.ntry = 1; me.nat = Date.now();
      sign([pth('a')]).then(function (n) {
        if (X !== me) return;
        if (!n) { pause(); me.msg = '소리를 불러오지 못했어요. 연결을 확인하고 다시 눌러 주세요.'; pPl(); pFt(); return; }
        a.src = me.url[pth('a')]; me.want = me.t;   /* 받는 사이에 옮긴 자리 그대로 */
        if (go || me.go) play(null, me.stop, true);
      });
    });
    a.src = X.url[pth('a')] || '';
    return a;
  }
  /* 듣는 속도: 채점한 뒤에만(푸는 동안은 늘 시험과 같은 1배) · 고른 값은 이 기기에 둠(영상 배속과 같은 화면 취향) */
  var RK = 'lec-lisr', RT = [1, 0.75, 1.25];
  function rate() {
    var a = X.au, v = 1;
    if (X.v === 'rt' || X.v === 'xs') { if (!X.sp) { try { X.sp = +w.localStorage.getItem(RK) || 1; } catch (e) { X.sp = 1; } if (RT.indexOf(X.sp) < 0) X.sp = 1; } v = X.sp; }
    if (!a) return v;
    try { a.defaultPlaybackRate = v; if (a.playbackRate !== v) a.playbackRate = v; } catch (e2) { /* 없음 */ }
    return v;
  }
  function speed() {
    rate();
    X.sp = RT[(RT.indexOf(X.sp) + 1) % RT.length];
    try { if (X.sp === 1) w.localStorage.removeItem(RK); else w.localStorage.setItem(RK, String(X.sp)); } catch (e) { /* 없음 */ }
    rate(); bPl();
  }
  function playing() { return !!(X.au && !X.au.paused && !X.au.ended && !X.au.error); }   /* 못 연 소리는 paused 가 false 로 남음 */
  function seek(t) {
    var a = au();
    X.t = t; X.last = -1;
    if (a.readyState >= 1) { X.want = null; try { a.currentTime = t; } catch (e) { X.want = t; } }
    else X.want = t;
  }
  function play(t, stop, re) {   /* re = 저절로 다시 낸 것(학생이 누른 것이 아님) */
    var a = au(), p, me = X;
    X.stop = stop || 0; X.go = true; X.from = null; X.hr = 1;   /* hr = 이 기기에서 소리를 만졌음 */
    if (X.msg) { X.msg = ''; pFt(); }
    if (X.ntry && !re) { X.ntry = 0; X.nat = 0; if (a.error) { a.src = X.url[pth('a')] || a.src; if (t == null) t = X.t; } }
    if (t != null) seek(t);
    else if (a.readyState < 1 && X.want == null) X.want = X.t;
    X.pi = itemAt(X.t);
    rate();
    if (X.o.sess) X.o.sess();   /* 아이폰 무음 스위치가 켜져 있어도 들림 */
    p = a.play();
    if (p && p.then) p.then(null, function (e) {
      if (X !== me || (e && e.name === 'AbortError') || !a.paused) return;
      me.go = false; me.wait = false; pPl();
    });
    media();
    pPl();
  }
  function pause() { if (X && X.au) { X.go = false; try { X.au.pause(); } catch (e) { /* 없음 */ } } }
  function tick() {
    var a = X.au, t, c, i;
    if (X.want != null || a.seeking) return;
    t = X.t = a.currentTime;
    if (!a.paused) {
      if (X.last >= 0 && t > X.last && t - X.last < 2.5) { c = Math.floor(t / 10); if (!X.seen[c]) { X.seen[c] = 1; X.sd = true; } }
      X.last = t;
      if (X.stop && t >= X.stop) { X.stop = 0; pause(); }
      if (X.v === 'rt' || X.v === 'xs') soon(t);
      if (X.sd && Date.now() - X.sat > 60000) { X.sd = false; dirty(10); }
    }
    i = itemAt(t);
    if (i !== X.pi) { X.pi = i; if (X.v === 'q' && !a.paused) X.due = i; pPl(); }
    /* 다음 번호로 넘어감 = 아직 안 고른 문항이면 2.5초 더 둠(늦게 누른 답이 다음 번호에 들어가지 않게) */
    if (X.due != null && X.v === 'q') {
      if (same(X.cur, X.due)) X.due = null;
      else if (X.pick[X.cur] || t >= X.at[X.due] + 2.5) show(X.due, 1);
    }
    pTm();
  }
  /* 화면이 저절로 꺼지지 않게(재생하는 동안만) */
  function wake(on) {
    var me = X, n = w.navigator;
    if (!on) { if (me.wl) { try { me.wl.release(); } catch (e) { /* 없음 */ } me.wl = null; } return; }
    if (me.wl || !n.wakeLock || !n.wakeLock.request || D.visibilityState !== 'visible') return;
    try {
      n.wakeLock.request('screen').then(function (l) {
        if (X !== me || !playing()) { l.release(); return; }
        me.wl = l; l.addEventListener('release', function () { if (me.wl === l) me.wl = null; });
      }, function () { /* 없음 */ });
    } catch (e2) { /* 없음 */ }
  }
  /* 잠금 화면의 재생 단추 */
  function media() {
    var s = w.navigator.mediaSession, me = X;
    if (!s) return;
    try {
      if (w.MediaMetadata) s.metadata = new w.MediaMetadata({ title: lisT(X.r.title), artist: '히즈클래스' });
      s.setActionHandler('play', function () { if (X === me) press(); });
      s.setActionHandler('pause', function () { if (X === me) pause(); });
    } catch (e) { /* 없음 */ }
  }
  function mediaOff() {
    var s = w.navigator.mediaSession;
    if (!s) return;
    try { s.metadata = null; s.setActionHandler('play', null); s.setActionHandler('pause', null); } catch (e) { /* 없음 */ }
  }
  /* 큰 단추 */
  function press() {
    var i;
    if (playing()) { pause(); return; }
    if (X.v === 'rt' || X.v === 'xs') { i = kk(); if (X.au && X.t >= X.at[i] && X.t < e1(i) - 0.7) play(null, e1(i)); else play(a0(i), e1(i)); return; }
    if (X.from != null) { i = X.from; play(X.at[i]); if (!same(i, X.cur)) show(i); return; }
    if (X.t >= X.dur - 1) play(X.at[X.cur]); else { play(X.au && Math.abs(X.au.currentTime - X.t) < 1 ? null : X.t); if (!same(X.pi, X.cur)) show(X.pi); }   /* 나갔다 온 뒤 첫 재생 = 듣던 자리로 옮겨서 냄 */
  }

  /* ------------------------------------------------------------ 틀 */
  function frame(h) { X.o.app.innerHTML = '<div class="wrap lisw"><div class="sw">' + h + '</div></div>'; if (X.o.drawn) X.o.drawn(); }
  function head(b, t, c, pct) {
    return '<div class="shd t"><button class="backb" type="button" data-l="back"><span class="ar" aria-hidden="true">‹</span>' + b + '</button><h1 class="sht">' + esc(t) + '</h1><span class="sc" id="lsC">' + (c || '') + '</span></div>' +
      '<div class="sbar" aria-hidden="true"><b id="lsB" style="width:' + (pct || 0) + '%"></b></div>';
  }
  function wide() { var e = X.o.app.firstChild; if (e) e.className += ' lb'; }   /* 아래 막대만큼 자리를 비움 */
  function barHTML() {
    return '<div class="lbar" role="group" aria-label="다시 듣기"><div class="lbt"><span id="lsT">0:00</span><div class="lpk" id="lsK" role="slider" tabindex="0" aria-label="듣는 자리" aria-valuemin="0" aria-valuemax="0" aria-valuenow="0"><u id="lsU"></u></div><span id="lsE">0:00</span></div>' +
      '<div class="lbr"><button class="lpb" id="lsP" type="button" data-l="play" aria-label="듣기">' + PLAY + '</button>' +
      '<button class="lbb" id="lbS" type="button" data-l="sb"></button><button class="lbb" id="lbV" type="button" data-l="sp"></button><button class="lbb" id="lbB" type="button" data-l="bl" hidden><i>' + BL + '</i>빈칸</button><span class="lbz" id="lbR" style="display:contents"></span></div></div>';
  }
  /* 막대 그리기: 문항이 바뀜 · 고름 · 멈춤 · 속도 */
  function bPl() {
    var b = $('lsP'), k = kk(), s = sy(k), on = playing(), v = rate(), e, h, r = X.rt, n;
    if (!b || !$('lbS')) return;
    if (b.getAttribute('data-on') !== (on ? '1' : '0')) { b.setAttribute('data-on', on ? '1' : '0'); b.innerHTML = on ? PAUSE : PLAY; }
    b.setAttribute('aria-label', on ? '멈추기' : nm(k) + ' 듣기');
    e = $('lbS');
    if (e.getAttribute('data-s') !== (s ? '1' : '0')) { e.setAttribute('data-s', s ? '1' : '0'); e.innerHTML = '<i>' + BK + '</i>' + (s ? '문장 다시' : '5초 뒤로'); }
    e = $('lbV'); h = '<i>' + v + '배</i>속도';
    if (e.getAttribute('data-v') !== String(v)) { e.setAttribute('data-v', String(v)); e.innerHTML = h; }
    e.className = 'lbb' + (v !== 1 ? ' on' : ''); e.setAttribute('aria-label', '듣는 속도 ' + v + '배');
    e = $('lbB'); n = s && isArr(s.b) && s.b.length && (X.v === 'xs' || r.p);
    e.hidden = !n; e.className = 'lbb' + (X.bl ? ' on' : ''); e.setAttribute('aria-pressed', X.bl ? 'true' : 'false');
    e = $('lbR');
    if (X.msg) h = '<span class="lbg no" role="alert">' + esc(X.msg) + '</span>';
    else if (X.v === 'xs') h = '<button class="lbx" type="button" data-l="xg" aria-label="' + nm(k) + ' ' + xn() + '로 가기">' + nm(k) + '<small>' + esc(X.ty[k] || '') + '</small></button>';
    else if (!r.p) h = '<span class="lbg">다시 골라 보세요</span>';
    else { n = r.i + 1 < r.a.length ? r.a[r.i + 1] : -1; h = '<button class="lbn" type="button" data-l="next">' + (n >= 0 ? '다음 ' + (n + 1) + '번' : '결과 보기') + '</button>'; }
    if (X.br !== h || !e.firstChild) { X.br = h; e.innerHTML = h; e.parentNode.parentNode.className = 'lbar' + (/data-l="next"/.test(h) ? ' nx' : ''); }
    bTm();
  }
  function bTm() {
    var a = $('lsT'), k = kk(), z0 = a0(k), z1 = e1(k), t, c;
    if (!a || !$('lsE') || X.dr != null) return;
    t = X.want != null ? X.want : X.t; c = Math.max(0, Math.min(z1 - z0, t - z0));
    if (t < X.at[k] - 0.5 || t > endOf(k) + 1) c = 0;
    a.textContent = mmss(c); $('lsE').textContent = mmss(z1 - z0);
    $('lsU').style.width = (c * 100 / Math.max(1, z1 - z0)).toFixed(2) + '%';
    a = $('lsK'); a.setAttribute('aria-valuemax', String(Math.round(z1 - z0))); a.setAttribute('aria-valuenow', String(Math.floor(c))); a.setAttribute('aria-valuetext', nm(k) + ' ' + mmss(c));
    cue();
  }
  /* 문장 다시(-1) · 다음 문장(1): 문장이 막 시작했을 때 다시 누르면 앞 문장 · 문장 자료가 없으면 5초 */
  function hop(d) {
    var k = kk(), s = sy(k), t = X.want != null ? X.want : X.t, i;
    if (!s) { play(Math.max(X.at[k], Math.min(endOf(k) - 1, t + 5 * d)), endOf(k)); return; }
    if (t < X.at[k] - 0.5 || t > endOf(k) + 1) { play(a0(k), e1(k)); return; }
    i = -1;
    while (i + 1 < s.s.length && s.s[i + 1][0] <= t + 0.06) i += 1;
    if (d > 0) i += 1; else if (i >= 0 && t - s.s[i][0] < 1.5) i -= 1;
    i = Math.max(0, Math.min(s.s.length - 1, i));
    play(s.s[i][0], e1(k));
  }
  /* 다음 문장이 시작하는 때에 맞춰 표시를 옮김(timeupdate 는 0.25초마다라 늦음) */
  function soon(t) {
    var s = sy(kk()), i, d, me = X;
    if (!s || X.cu) return;
    for (i = 0; i < s.s.length; i += 1) {
      d = s.s[i][0] - t;
      if (d > 0.02 && d < 0.4) { X.cu = setTimeout(function () { me.cu = 0; if (X !== me || !playing() || me.want != null) return; me.t = me.au.currentTime; bTm(); }, d * 1000 / rate()); return; }
    }
  }
  function box(b, u, v) { return 'left:' + (b[0] * 100 / u).toFixed(3) + '%;top:' + (b[1] * 100 / v).toFixed(3) + '%;width:' + ((b[2] - b[0]) * 100 / u).toFixed(3) + '%;height:' + ((b[3] - b[1]) * 100 / v).toFixed(3) + '%'; }
  function xp(k) { return X.v === 'xs' ? X.xw && X.xw[k] : X.v === 'rt' && X.rt.p ? X.xw && X.xw[k] : null; }
  /* 해설 그림 + 문장 자리 */
  function xPic(k, im) {
    var p = D.createElement('div'), s = sy(k);
    p.className = 'lxp' + (s ? ' s' : ''); p.k = k;
    p.appendChild(im);
    if (!X.xw) X.xw = {};
    X.xw[k] = p;
    if (s && X.bl) blanks(p);
    return p;
  }
  function blanks(p) {   /* 가릴 낱말 */
    var s = sy(p.k), a = p.querySelectorAll('.lbk'), i, z = X.xs[p.k], h = '';
    for (i = 0; i < a.length; i += 1) p.removeChild(a[i]);
    if (!X.bl || !s || !isArr(s.b)) return;
    for (i = 0; i < s.b.length; i += 1) h += '<button type="button" class="lbk" data-l="bk" aria-label="' + (i + 1) + '번째 빈칸 보기" style="' + box(s.b[i].slice(1), z[0], z[1]) + '"></button>';
    p.insertAdjacentHTML('beforeend', h);
  }
  function blToggle() {
    var k, a, i;
    X.bl = !X.bl;
    for (k in X.xw) { if (Object.prototype.hasOwnProperty.call(X.xw, k)) blanks(X.xw[k]); }
    a = X.o.app.querySelectorAll('.lxh');
    for (i = 0; i < a.length; i += 1) a[i].textContent = tip();
    bPl();
  }
  function tip() { return X.bl ? '빈칸을 누르면 낱말이 보여요.' : '문장을 누르면 거기부터 들려요.'; }
  /* 지금 들리는 문장 표시 + 따라가기(앞 문장이 화면에 보이던 때만) */
  function cue() {
    var k = kk(), n = sAt(k, X.want != null ? X.want : X.t), p = xp(k), a, i, s, z, h = '', o, was = X.sn;
    if (X.t < X.at[k] - 0.5) n = -1;
    if (X.sn === n && X.sk === k && X.se === p) return;
    if (X.se) { a = X.se.querySelectorAll('i'); for (i = 0; i < a.length; i += 1) X.se.removeChild(a[i]); }
    o = X.sk === k && X.se === p; X.sn = n; X.sk = k; X.se = p;
    if (n < 0 || !p) return;
    s = sy(k).s[n]; z = X.xs[k];
    for (i = 2; i < s.length; i += 1) h += '<i style="' + box(s[i], z[0], z[1]) + '"></i>';
    p.insertAdjacentHTML('beforeend', h);
    if (o && was >= 0 && playing() && s[2]) follow(p, s, z, sy(k).s[was]);
  }
  function follow(p, s, z, q) {
    var r = p.getBoundingClientRect(), f = r.height / z[1], vh = (w.innerHeight || 700) - 112, y0, y1, a, b;
    if (!q || !q[2] || Date.now() - (X.us || 0) < 2500) return;   /* 학생이 막 손으로 움직였으면 그대로 둠 */
    a = r.top + q[2][1] * f; b = r.top + q[q.length - 1][3] * f;
    if (b < 0 || a > vh) return;
    y0 = r.top + s[2][1] * f; y1 = r.top + s[s.length - 1][3] * f;
    if (y1 <= vh - 28 && y0 >= 8) return;
    glide((w.pageYOffset || 0) + y0 - Math.max(12, Math.round(vh * 0.3)));
  }
  /* 듣기를 눌렀는데 들릴 문장이 화면 밖이면 그 자리로(막 스크롤해 둔 해설지에서도 글과 소리가 함께) */
  function eye() {
    var k = kk(), p = xp(k), s = sy(k), n, r, y, vh = (w.innerHeight || 700) - 112;
    if (!p || !s) return;
    n = Math.max(0, sAt(k, X.want != null ? X.want : X.t));
    if (X.t < X.at[k] - 0.5 || X.t > endOf(k) + 1) n = 0;
    if (!s.s[n] || !s.s[n][2]) return;
    r = p.getBoundingClientRect(); y = r.top + s.s[n][2][1] * r.height / X.xs[k][1];
    if (y >= 8 && y <= vh - 60) return;
    X.us = 0; glide((w.pageYOffset || 0) + y - (n ? Math.round(vh * 0.3) : 96));
  }
  function glide(y) {
    var c = w.matchMedia && w.matchMedia('(prefers-reduced-motion:reduce)').matches;
    X.gl = Date.now();
    try { w.scrollTo({ top: Math.max(0, y), behavior: c ? 'auto' : 'smooth' }); } catch (e) { smooth(y); }
  }
  /* 해설 그림을 누름: 대본의 문장 = 거기부터 들음 · 그 밖(머리 · 낱말 풀이) = 크게 보기 */
  function tapX(p, e) {
    var s = sy(p.k), im = p.querySelector('img'), r, x, y, i, j, b, d, m = 1e9, n = -1, z, g;
    if (!s || !im) return false;
    r = p.getBoundingClientRect(); z = X.xs[p.k];
    if (!r.width || !r.height) return false;
    x = (e.clientX - r.left) * z[0] / r.width; y = (e.clientY - r.top) * z[1] / r.height;
    for (i = 0; i < s.s.length; i += 1) {
      for (j = 2; j < s.s[i].length; j += 1) {
        b = s.s[i][j]; g = (b[3] - b[1]) * 0.16;
        if (y < b[1] - g || y > b[3] + g) continue;
        d = Math.max(0, b[0] - x, x - b[2]) + Math.max(0, b[1] - y, y - b[3]) * 3;
        if (d < m) { m = d; n = i; }
      }
    }
    if (n < 0) return false;
    if (X.v === 'xs') X.xk = p.k;
    X.us = 0;
    play(s.s[n][0], e1(p.k));
    return true;
  }
  function player() {
    return '<div class="lsp"><button class="lpb" type="button" data-l="play" id="lsP"></button><div class="lpm"><b id="lsL"></b>' +
      '<span class="lpk" id="lsK" role="slider" tabindex="0" aria-label="듣는 자리" aria-valuemin="0" aria-valuemax="' + Math.floor(X.dur) + '"><u id="lsU"></u></span>' +
      '<span class="lpt"><span id="lsT">0:00</span><span>' + mmss(X.dur) + '</span></span></div><button class="lrp" type="button" data-l="redo" id="lsR">' + REDO + '</button></div>';
  }
  function info(msg, re) {
    X.v = 'info';
    if (X.k === 'doc') { docFrame('<div class="ldm"><p>' + esc(msg) + '</p>' + (re ? '<button class="btn-fill" type="button" data-l="again">다시 해 보기</button>' : '<button class="btn-fill" type="button" data-l="back">목록으로</button>') + '</div>'); return; }
    frame(head('목록', shortT(X.o.title)) + '<div class="sres"><p class="sr2">' + esc(msg) + '</p>' + (re ? '<button class="stxt" type="button" data-l="again">다시 해 보기</button>' : '') + '<button class="btn-fill" type="button" data-l="back">목록으로</button></div>');
  }
  function fail(r) {
    var e = r && r.err;
    if (X.o.on.gone(r)) return;
    if (e === 'none') { info(X.k === 'doc' ? '지금은 볼 수 없는 자료예요.' : '지금은 들을 수 없는 듣기예요.', false); return; }
    info(X.o.net(), true);
  }

  /* ------------------------------------------------------------ 듣기: 받기 */
  function take(r) {
    X.r = r; X.n = r.n; X.at = r.at || zero(r.n); X.dur = +r.dur || 0;
    X.qs = isArr(r.q) ? r.q : []; X.g = !!(r.me && r.me.g);
    X.pick = isArr(r.pick) && r.pick.length === r.n ? r.pick.slice() : zero(r.n);
    X.fix = isArr(r.fix) && r.fix.length === r.n ? r.fix.slice() : zero(r.n);
    X.ans = isArr(r.ans) ? r.ans : null; X.ty = isArr(r.ty) ? r.ty : []; X.xs = isArr(r.x) ? r.x : [];
    X.c = zero(r.n);
  }
  function lisLoad() {
    var me = X;
    X.v = 'load';
    frame(head('목록', shortT(X.o.title)) + '<div class="sload"></div>');
    me.o.api.lisOpen(me.o.key, me.id).then(function (r) {
      var l, i, s, a, c, v;
      if (X !== me) return;
      if (!r || !r.ok) { fail(r); return; }
      take(r);
      if (me.o.cel) { me.o.cel.pre('mini'); me.o.cel.pre('lis'); }
      s = String(r.seen || '');
      for (i = 0; i < s.length; i += 1) { if (s.charAt(i) === '1') X.seen[i] = 1; }
      l = lget();
      if (l) {
        c = String(l.c || '');
        for (i = 0; i < X.n; i += 1) {
          v = X.g ? (isArr(l.f) ? l.f[i] : 0) : l.p[i];
          if (!(v >= 1 && v <= 5)) continue;
          if (X.g) { if (c.charAt(i) !== '1' || fixed(i) || v === X.fix[i]) continue; X.fix[i] = v; }
          else { if (v === X.pick[i] || (X.pick[i] && c.charAt(i) !== '1')) continue; X.pick[i] = v; }
          mk(i); X.d = true;
        }
        s = String(l.s || '');
        for (i = 0; i < s.length; i += 1) { if (s.charAt(i) === '1' && !X.seen[i]) { X.seen[i] = 1; X.d = true; } }
        if (!X.g && +l.t > 0 && +l.t < X.dur - 5) { X.t = +l.t; X.hr = 1; }
        if (X.g && !X.d) lput();   /* 채점이 끝난 옛 기록 = 지움 */
      }
      if (!X.g && !X.hr && count(X.pick) && nextEmpty(-1) >= 0) X.t = X.at[nextEmpty(-1)];   /* 듣던 자리가 없으면(소리 없이 고르다 나감 · 다른 기기) 남은 문항부터 */
      a = [pth('a')].concat(listOf('q', X.qs), X.g ? listOf('x', X.xs) : []);
      sign(a).then(function (n) {
        if (X !== me) return;
        if (!n) { info(me.o.net(), true); return; }
        if (X.d) dirty(1500);
        if (X.g) { X.v = 'res'; drawRes(); } else { X.pi = X.cur = itemAt(X.t); if (X.pick[X.cur] && nextIn(X.cur) >= 0) X.cur = nextIn(X.cur); drawQ(); }
        au();   /* 소리 길이를 미리 받음 */
      });
    });
  }
  function nextEmpty(i) { var j; for (j = i + 1; j < X.n; j += 1) { if (!X.pick[j]) return j; } for (j = 0; j < i; j += 1) { if (!X.pick[j]) return j; } return -1; }
  /* 듣던 문항을 고른 뒤 = 다음으로 들을 문항(안 고른 것) · 없으면 -1 · 이 기기에서 소리를 안 튼 교실에서는 없음(고르면 저절로 다음 번호) */
  function nx() { var i = X.cur; return X.hr && !X.g && !X.busy && !X.mv && (X.from == null || X.from === i) && X.pick[i] && same(i, X.pi) && nextIn(i) < 0 ? nextEmpty(i) : -1; }
  function nextIn(i) { var j; for (j = 0; j < X.n; j += 1) { if (j !== i && same(i, j) && !X.pick[j]) return j; } return -1; }   /* 같은 글의 안 고른 문항 */

  /* ------------------------------------------------------------ 듣기 1: 듣고 고르기 */
  function drawQ() {
    X.v = 'q';
    frame(head('그만', shortT(X.r.title), '', 0) + player() + '<div class="sq lq" id="lsQ"></div>' + a5HTML() + '<div class="n6' + (X.n > 18 ? ' n7' : '') + '" id="lsN"></div><div class="ft" id="lsF"></div>');
    X.fk = '';
    pAll();
    pre(X.cur);
  }
  function a5HTML() {
    var h = '<div class="a5" id="lsA" role="group">', i;
    for (i = 1; i <= 5; i += 1) h += '<button type="button" class="sopt" data-l="p' + i + '">' + cn(i) + '</button>';
    return h + '</div>';
  }
  function show(i, auto) {
    var q, r;
    X.cur = i; X.due = null;
    if (X.mv) { clearTimeout(X.mv); X.mv = 0; }
    if (auto) X.no = Date.now() + 700;
    pAll();
    pre(i);
    q = $('lsQ');
    if (auto && q && (r = q.getBoundingClientRect()).top < 0) smooth((w.pageYOffset || 0) + r.top - 130);
  }
  function pAll() { pPl(); pTm(); pQ(); pA(); pN(); pFt(); pHd(); }
  function pHd() {
    var c = $('lsC'), b = $('lsB');
    if (X.v !== 'q') return;
    if (c) c.textContent = (X.cur + 1) + ' / ' + X.n;
    if (b) b.style.width = Math.round(count(X.pick) * 100 / X.n) + '%';
  }
  function pQ() {
    var q = $('lsQ'), i = X.v === 'rt' ? X.rt.a[X.rt.i] : X.cur, im;
    if (!q) return;
    im = q.firstChild;
    if (im && (im.im || im) === X.im['q' + i]) return;   /* 벌써 보임(못 받은 그림의 단추도) */
    im = pic('q', i);
    q.innerHTML = im ? '' : '<p class="lqt"><b>' + (i + 1) + '번</b>시험지를 보면서 고르세요.</p>';
    if (im) q.appendChild(im);
  }
  function pA() {
    var b = $('lsA'), i, e, k, v, a, o;
    if (!b) return;
    k = X.v === 'rt' ? X.rt.a[X.rt.i] : X.cur;
    b.setAttribute('aria-label', (k + 1) + '번 답 고르기');
    for (i = 0; i < 5; i += 1) {
      e = b.children[i]; v = i + 1;
      if (X.v === 'q') { a = X.pick[k] === v; e.className = 'sopt' + (a ? ' pk' : ''); e.setAttribute('aria-pressed', a ? 'true' : 'false'); continue; }
      o = X.rt.p ? (v === X.ans[k] ? ' ok' : (v === X.rt.p || v === X.pick[k] ? ' no' : '')) : (v === X.pick[k] ? ' no' : '');
      e.className = 'sopt' + o;
      e.innerHTML = cn(v) + (o === ' ok' ? '<small>' + CK + '</small>' : o === ' no' ? '<small>' + XX + '</small>' : '');
      e.setAttribute('aria-label', v + '번' + (o === ' ok' ? ' 정답' : o === ' no' ? ' 틀림' : ''));
      e.disabled = !!X.rt.p || v === X.pick[k];
    }
  }
  function pN() {
    var b = $('lsN'), h = '', i;
    if (!b || X.v !== 'q') return;
    if (b.children.length !== X.n) {
      for (i = 0; i < X.n; i += 1) h += '<button type="button" data-l="n' + i + '"></button>';
      b.innerHTML = h;
    }
    for (i = 0; i < X.n; i += 1) {
      h = b.children[i];
      h.className = i === X.cur ? 'on' : '';
      h.innerHTML = (i + 1) + (X.pick[i] ? '<b>' + X.pick[i] + '</b>' : '');
      h.setAttribute('aria-label', (i + 1) + '번' + (X.pick[i] ? ' · 고른 답 ' + X.pick[i] : ' · 아직'));
      if (i === X.cur) h.setAttribute('aria-current', 'true'); else h.removeAttribute('aria-current');
    }
  }
  function pFt() {
    var f = $('lsF'), n, h, k, g, j;
    if (X.v === 'rt' || X.v === 'xs') { bPl(); return; }
    if (!f || X.v !== 'q') return;
    n = X.n - count(X.pick); j = nx();
    h = '<p class="err" role="alert">' + esc(X.msg || '') + '</p>' + (n ? (j < 0 ? '<button class="off" type="button" data-l="left">' + n + '문항 남았어요</button>' : '<button class="btn-fill" type="button" data-l="go">' + (j < X.cur ? nm(j) + ' 듣기' : '다음 문제 듣기') + '</button>')
      : '<p class="lsh">채점하면 답을 바꿀 수 없어요</p><button class="btn-fill" type="button" data-l="end"' + (X.busy ? ' disabled' : '') + '>' + (X.busy ? '채점하는 중' : '채점하기') + '</button>');
    k = h;
    if (k === X.fk) return;
    X.fk = k; f.innerHTML = h;
    f.className = n ? 'ft up' : 'ft';   /* 푸는 동안 = ①~⑤ 바로 아래 · 채점하기 = 맨 아래(다음 문제를 누르던 손이 채점을 누르지 않게) */
    g = n ? $('lsN') : null;
    if (f.nextSibling !== g) f.parentNode.insertBefore(f, g);
  }
  function pPl() {
    var b = $('lsP'), l = $('lsL'), r = $('lsR'), on, i, t;
    if (X.v === 'rt' || X.v === 'xs') { bPl(); return; }
    if (!b) return;
    on = playing();
    i = !on && X.from != null ? X.from : (X.pi < 0 ? X.cur : X.pi);
    t = nm(i) + (on ? (X.wait ? ' 불러오는 중' : ' 듣는 중') : ' 듣기');
    if (b.getAttribute('data-on') !== (on ? '1' : '0')) { b.setAttribute('data-on', on ? '1' : '0'); b.innerHTML = on ? PAUSE : PLAY; }
    b.setAttribute('aria-label', on ? '멈추기' : t);
    if (l.textContent !== t) l.textContent = t;
    r.setAttribute('aria-label', nm(X.cur) + ' 처음부터 다시 듣기');
    pTm(); pFt();
  }
  function pTm() {
    var a = $('lsT'), u = $('lsU'), k = $('lsK'), t;
    if (X.v === 'rt' || X.v === 'xs') { bTm(); return; }
    if (!a || X.dr != null) return;   /* 끄는 동안 = 손가락 자리 그대로 */
    t = !playing() && X.from != null && X.v === 'q' ? X.at[X.from] : (X.want != null ? X.want : X.t);
    a.textContent = mmss(t);
    u.style.width = (X.dur ? Math.min(100, t * 100 / X.dur) : 0).toFixed(2) + '%';
    k.setAttribute('aria-valuenow', String(Math.floor(t)));
    k.setAttribute('aria-valuetext', nm(itemAt(t)) + ' ' + mmss(t));
  }
  function mv(i, ms) { if (X.mv) clearTimeout(X.mv); var me = X; X.mv = setTimeout(function () { if (X !== me || me.v !== 'q') return; me.mv = 0; if (!playing()) me.from = same(i, me.pi) && me.t < me.dur - 1 ? null : i; show(i, 1); me.no -= 600; me.pt = Date.now(); }, ms); }   /* 고른 뒤 넘어간 것 = 0.1초만 막음(빨리 이어 고르게) */
  function late() { return Date.now() < (X.no || 0); }   /* 화면이 저절로 바뀐 바로 뒤 = 앞 문항에 하려던 누름(문항마다 높이가 달라 같은 자리에 번호 칸이나 답이 옴) */
  function pick(v) {
    var j;
    if (X.v === 'rt') { rtPick(v); return; }
    if (X.v !== 'q' || X.g || X.busy || late() || X.mv) return;
    X.pt = Date.now();
    if (X.pick[X.cur] !== v) { X.pick[X.cur] = v; mk(X.cur); X.msg = ''; dirty(); }
    pA(); pN(); pHd();
    j = nextIn(X.cur);   /* 16번 → 17번 */
    if (j < 0) {
      if (!playing()) j = nextEmpty(X.cur);   /* 소리가 멈춰 있으면 다음 번호로 */
      else if (X.due != null && !same(X.due, X.cur)) j = X.due;
      else if (!same(X.pi, X.cur)) j = X.pi;   /* 밀린 문항을 고른 뒤 = 지금 듣는 문항으로 */
    }
    if (j >= 0) mv(j, 360);
    pFt();   /* 저절로 넘어갈 때 «다음 문제 듣기»가 번쩍이지 않게 mv 뒤에 */
    if (playing() && nx() >= 0) seeF();
  }
  function go() {   /* 다음 문제 듣기 = 남은 소리를 기다리지 않고 다음 문항 처음부터 */
    var j = nx();
    if (X.v !== 'q' || j < 0 || late() || Date.now() - (X.pt || 0) < 350) return;   /* 답을 빨리 두 번 누른 것 */
    play(X.at[j]); show(j, 1);
  }
  function seeF() {   /* 문항이 길어 단추가 화면 아래로 잘리면 그만큼만 올림 */
    var f = $('lsF'), d = f.getBoundingClientRect().bottom + (parseFloat(w.getComputedStyle(f).scrollMarginBottom) || 10) - (w.innerHeight || 0);
    if (d > 0) { X.pt += 350; glide((w.pageYOffset || 0) + d); }   /* 올라온 단추를 답 누르던 손이 누르지 않게 */
  }
  function cell(i) {
    if (X.v !== 'q') return;
    if (!playing()) X.from = same(i, X.pi) && X.t < X.dur - 1 && X.t > 0 ? null : i;
    show(i);
  }
  function grade() {
    var me = X;
    if (X.busy || X.v !== 'q' || count(X.pick) < X.n) return;
    if (X.tm) { clearTimeout(X.tm); X.tm = 0; }
    pause();
    X.busy = true; X.msg = ''; pFt();
    me.o.hold(1);
    me.o.api.lisSave(me.o.key, me.id, { pick: X.pick, seen: seenS(), end: true }).then(function (r) {
      me.o.hold(-1);
      if (r && r.ok && r.me) me.o.on.me(me.id, r.me);
      if (X !== me) return;
      me.busy = false;
      if (r && r.ok && r.me && r.me.g) { graded(r); return; }
      if (me.o.on.gone(r)) return;
      me.d = true;
      me.msg = r && r.err === 'none' ? '지금은 채점할 수 없는 듣기예요.' : '채점하지 못했어요. 연결을 확인하고 다시 눌러 주세요.';
      pFt();
    });
  }
  function graded(r) {
    pause();
    take(r); lput();
    X.d = false; X.busy = false; X.from = null; X.due = null; X.msg = '';
    if (X.tm) { clearTimeout(X.tm); X.tm = 0; }
    if (X.mv) { clearTimeout(X.mv); X.mv = 0; }
    celAt(wrong().length ? 'mini' : 'lis');
    drawRes(); smooth(0); celGo();
    sign(listOf('x', X.xs));   /* 해설 주소는 결과를 보는 동안 받아 둠 */
  }

  /* CEL(12-30) 오늘 처음 채점한 회차 = 헤드폰을 낀 모습(mini) · 모두 맞힘 · 다시 모두 맞힘 = 전구(lis) · X.ce = 이 결과 화면에 서 있는 것 */
  function celAt(k) { var c = X.o.cel; if (c && X.ce !== k && c.ok(k) && c.lis(X.id)) { X.ce = k; X.cg = true; } }
  function celGo() { if (X.cg) { X.cg = false; X.o.cel.run(X.ce); } }

  /* ------------------------------------------------------------ 듣기 2: 채점한 뒤 */
  function drawRes() {
    var b = wrong(), left = [], h, i, k;
    X.v = 'res';
    for (i = 0; i < b.length; i += 1) { if (!fixed(b[i])) left.push(b[i]); }
    X.left = left;
    h = head('목록', shortT(X.r.title), '채점 끝', 100) +
      '<div class="sq big' + (X.ce ? ' ce' : '') + '" role="status"><b>' + (X.n - b.length) + ' <em>/ ' + X.n + '</em></b><span>' + (!b.length ? '모두 맞았어요' : left.length ? '틀린 문항 ' + b.length + '개' : (X.ce ? '' : '틀린 문항 ' + b.length + '개 · ') + '다시 모두 맞혔어요') + '</span></div>' + (X.ce ? X.o.cel.html(X.ce) : '') + '<div class="n6 r' + (X.n > 18 ? ' n7' : '') + (X.ce ? ' ce' : '') + '">';
    for (i = 0; i < X.n; i += 1) {
      k = X.pick[i] !== X.ans[i];
      h += '<button type="button" data-l="c' + i + '"' + (k ? ' class="x"' : '') + ' aria-label="' + (i + 1) + '번 ' + (k ? '틀림 · 다시 듣기' : '맞음 · ' + xn() + ' 보기') + '">' + (i + 1) + (k ? XX : CK) + '</button>';
    }
    h += '</div>';
    if (b.length) {
      h += '<div class="wl">';
      for (i = 0; i < b.length; i += 1) h += '<button type="button" data-l="c' + b[i] + '"><b>' + (b[i] + 1) + '번</b><span>' + esc(X.ty[b[i]] || '') + '</span>' + (fixed(b[i]) ? '<em class="ok">' + CK + '다시 맞힘</em>' : '<em><span>내 답 ' + cq(X.pick[b[i]]) + '</span></em>') + '</button>';
      h += '</div>';
    }
    h += '<div class="ft">' + (left.length ? '<button class="btn-fill" type="button" data-l="rt">틀린 ' + left.length + '문항 다시 듣기</button>' : '<button class="btn-fill" type="button" data-l="back">목록으로</button>') +
      (hasX() ? '<button class="absln" type="button" data-l="xs"><span class="k">' + (xn() === '대본' ? '대본' : '해설지') + ' 보기</span></button>' : '') + '</div>';
    frame(h);
  }
  function hasX() { var i; for (i = 0; i < X.n; i += 1) { if (X.xs[i]) return true; } return false; }

  /* ------------------------------------------------------------ 듣기 3: 틀린 문항만 다시 */
  function rtOpen(i) {
    var a = X.left && X.left.length ? X.left.slice() : [], k;
    if (i != null) { k = a.indexOf(i); if (k < 0) { a = [i]; k = 0; } } else k = 0;
    if (!a.length) return;
    X.rt = { a: a, i: k, p: 0 };
    X.y = w.pageYOffset || 0;
    push('r');
    rtDraw(true);
  }
  function rtDraw(go) {
    var k = X.rt.a[X.rt.i];
    X.v = 'rt'; X.rt.p = 0; X.xw = {}; X.sn = -1; X.sk = -1; X.se = null; X.br = ''; X.msg = '';
    frame(head('그만', '틀린 문항', (X.rt.i + 1) + ' / ' + X.rt.a.length, Math.round((X.rt.i + 1) * 100 / X.rt.a.length)) +
      '<div class="sq lq" id="lsQ"></div>' + a5HTML() + '<div id="lsM"></div>' + barHTML());
    wide();
    smooth(0);
    if (go) { if (playing() && same(X.pi, k)) X.stop = e1(k); else play(a0(k), e1(k)); }   /* 16번 → 17번 = 같은 글이라 이어 들음 */
    bPl(); pQ(); pA();
  }
  function rtPick(v) {
    var k = X.rt.a[X.rt.i], m = $('lsM'), ok, a, was = fixed(k);
    if (X.rt.p || v === X.pick[k]) return;
    X.rt.p = v; ok = v === X.ans[k];
    if (ok || !was) { X.fix[k] = v; mk(k); dirty(600); }
    if (ok && !was && !wrong().filter(function (j) { return !fixed(j); }).length) celAt('lis');   /* 틀린 것을 이번에 처음 다시 모두 맞힘 → 결과로 돌아갈 때 */
    pA();
    m.innerHTML = '<p class="okl' + (ok ? '' : ' no') + '" role="status">' + (ok ? CK + '맞았어요' : '<span>정답은 ' + cq(X.ans[k]) + '번이에요</span>') + '</p>';
    if (X.xs[k]) {
      m.insertAdjacentHTML('beforeend', '<div class="sq lq"><p class="lqh">' + (k + 1) + '번 ' + xn() + '</p>' + (sy(k) ? '<p class="lxh">' + tip() + '</p>' : '') + '</div>');
      m.lastChild.appendChild(xPic(k, pic('x', k)));
    }
    bPl();
    a = $('lsA');   /* 답 단추가 맨 위로 오게 = 맞음 · 틀림과 해설이 한눈에 */
    if (a) { X.us = 0; glide((w.pageYOffset || 0) + a.getBoundingClientRect().top - 14); }
  }
  function rtNext() {
    if (!X.rt.p) return;
    if (X.rt.i + 1 >= X.rt.a.length) { back(); return; }
    X.rt.i += 1;
    rtDraw(true);
  }

  /* ------------------------------------------------------------ 해설지(문항마다 한 장) */
  function xsOpen(i) {
    var h, k, e, dup;
    pause();
    if (X.v !== 'xs') { X.y = w.pageYOffset || 0; push('x'); }
    X.v = 'xs'; X.xw = {}; X.sn = -1; X.sk = -1; X.se = null; X.br = ''; X.msg = '';
    X.xk = i != null ? i : 0;
    while (X.xk < X.n - 1 && !X.xs[X.xk]) X.xk += 1;
    h = head('결과', xn() === '대본' ? '영어 대본' : '해설지', X.n + '문항', 100) + (hasS() ? '<p class="lxt lxh">' + tip() + '</p>' : '') + '<div class="lxs">';
    for (k = 0; k < X.n; k += 1) {
      if (!X.xs[k]) continue;
      dup = k > 0 && X.xs[k - 1] && same(k, k - 1) && X.xs[k][0] === X.xs[k - 1][0] && X.xs[k][1] === X.xs[k - 1][1];   /* 16~17번 해설이 한 덩이인 시험지 = 한 번만 */
      if (dup) continue;
      e = k + 1 < X.n && X.xs[k + 1] && same(k, k + 1) && X.xs[k][0] === X.xs[k + 1][0] && X.xs[k][1] === X.xs[k + 1][1];
      h += '<div class="sq lq" id="lsX' + k + '"><p class="lqh">' + (e ? nm(k) : (k + 1) + '번') + '<span>' + esc(e ? '' : X.ty[k] || '') + '</span>' + mark(k, e) + '</p></div>';
    }
    frame(h + '</div>' + (X.url[pth('a')] ? barHTML() : ''));
    if ($('lbS')) wide();
    k = listOf('x', X.xs);
    for (e = 0; e < k.length; e += 1) { if (!X.url[k[e]]) { xsAgain(k); break; } }
    for (k = 0; k < X.n; k += 1) { e = $('lsX' + k); if (e) e.appendChild(xPic(k, lazy(k))); }
    e = i != null ? $('lsX' + i) || $('lsX' + (i - 1)) : null;
    X.gl = Date.now();
    smooth(e ? e.getBoundingClientRect().top + (w.pageYOffset || 0) - 12 : 0);
    bPl();
  }
  function hasS() { var i; for (i = 0; i < X.n; i += 1) { if (sy(i)) return true; } return false; }
  /* 소리가 멈춰 있을 때 = 화면에 보이는 문항이 «지금 문항»(▶ 를 누르면 보고 있는 것이 들림) */
  function xsSee() {
    var i, e, r, y = (w.innerHeight || 700) * 0.3, k = -1;
    if (!X || X.v !== 'xs' || playing()) return;
    for (i = 0; i < X.n; i += 1) { e = $('lsX' + i); if (!e) continue; r = e.getBoundingClientRect(); if (r.top > y) { if (k < 0) k = i; break; } k = i; }
    if (k < 0 || k === X.xk || same(k, X.xk) && !$('lsX' + X.xk)) return;
    X.xk = k; bPl();
  }
  function xsAgain(a) {   /* 채점할 때 해설 주소를 못 받았음 */
    var me = X;
    sign(a).then(function () { var i, im; if (X !== me) return; for (i = 0; i < me.n; i += 1) { im = me.im['x' + i]; if (!im || im.getAttribute('src')) continue; if (me.url[pth('x', i)]) im.src = me.url[pth('x', i)]; else { im.rt = 1; broke(im); } } });
  }
  function mark(k, two) {
    var a = [k], i, s = [], no = false;
    if (two) a.push(k + 1);
    for (i = 0; i < a.length; i += 1) { if (X.pick[a[i]] !== X.ans[a[i]]) no = true; s.push((two ? (a[i] + 1) + '번 ' : '') + '정답 ' + cq(X.ans[a[i]]) + (X.pick[a[i]] !== X.ans[a[i]] ? ' · 내 답 ' + cq(X.pick[a[i]]) : '')); }
    return '<em' + (no ? ' class="no"' : '') + '>' + s.join(' / ') + '</em>';
  }
  function lazy(k) {   /* 화면에 가까워질 때 받음 */
    var im = X.im['x' + k];
    if (im) { if (im.rt === 2) reimg(im); return im; }
    im = X.im['x' + k] = guard(new w.Image());
    im.loading = 'lazy'; im.alt = (k + 1) + '번 ' + xn(); im.width = +X.xs[k][0] || 780; im.height = +X.xs[k][1] || 400; im.setAttribute('data-l', 'z'); im.setAttribute('data-p', pth('x', k));
    if (X.url[pth('x', k)]) im.src = X.url[pth('x', k)];
    return im;
  }

  /* ------------------------------------------------------------ 문서 */
  function docFrame(h) {
    var o = X.o, r = X.r, n = r && isArr(r.pg) ? r.pg.length : 0;
    o.app.innerHTML = '<div class="lisd"><div class="ldh"><button class="backb" type="button" data-l="back"><span class="ar" aria-hidden="true">‹</span>목록</button><div class="ldt"><span>' + (n ? (r.k === 'img' ? '사진 · ' + n + '장' : '문서 · ' + n + '쪽') : '수업 자료') + '</span><h1>' + esc((r && r.title) || o.title) + '</h1></div>' +
      (X.sv ? '<a class="lds" data-l="sv" href="' + esc(X.sv) + '"' + (X.svw ? ' target="_blank" rel="noopener"' : '') + '>저장</a>' : '') + '</div><p class="ldn" id="ldN" role="status"></p>' + h + '</div>';
  }
  function dp(i, n) { return X.id + '/p' + (n >= 100 ? (i < 9 ? '00' : i < 99 ? '0' : '') + (i + 1) : p2(i + 1)) + '.webp'; }
  function docLoad() {
    var me = X;
    X.v = 'load';
    if (me.o.stage) me.o.stage(true);
    docFrame('');
    me.o.api.docOpen(me.o.key, me.id).then(function (r) {
      var a = [], i, n, f;
      if (X !== me) return;
      if (!r || !r.ok || !isArr(r.pg)) { fail(r); return; }
      X.r = r; n = r.pg.length;
      for (i = 0; i < n; i += 1) a.push(dp(i, n));
      f = X.f = r.f && r.f.e ? X.id + '/f.' + r.f.e : '';
      if (f) a.push(f);
      sign(a).then(function (c) {
        var h = '';
        if (X !== me) return;
        if (!c) { info(me.o.net(), true); return; }
        me.o.on.seen(me.id);
        X.v = 'doc';
        svSet();
        for (i = 0; i < n; i += 1) h += '<img alt="' + (i + 1) + (r.k === 'img' ? '번째 사진' : '쪽') + '" width="' + (+r.pg[i][0] || 1200) + '" height="' + (+r.pg[i][1] || 1700) + '" data-l="z" data-p="' + a[i] + '"' + (i > 1 ? ' loading="lazy"' : '') + ' src="' + esc(X.url[a[i]] || '') + '">';
        docFrame('<div class="ldp">' + h + '</div>');
        h = me.o.app.querySelectorAll('.ldp img');
        for (i = 0; i < h.length; i += 1) guard(h[i]);
      });
    });
  }
  function svSet() {   /* 저장 주소: 아이폰 = 새 창에서 열어 공유로 저장 · 그 밖 = 바로 받음(필기 PDF 와 같은 길) */
    var u = X.f && X.url[X.f], n;
    X.sat = Date.now();
    if (!u) return;
    X.svw = X.o.ios();
    n = String(X.r.title || '수업 자료').replace(/[\\\/:*?"<>|\u0000-\u001f\u007f]+/g, ' ').replace(/\s+/g, ' ').replace(/^\s+|[\s.]+$/g, '') || '수업 자료';
    X.sv = X.svw ? u : u + (u.indexOf('data:') === 0 || u.indexOf('blob:') === 0 ? '' : (u.indexOf('?') < 0 ? '?' : '&') + 'download=' + encodeURIComponent(n + '.' + X.r.f.e));
  }
  function svNew() {   /* 자료를 켜 둔 채 몇 시간 뒤 돌아옴 = 저장 주소를 새로 받음(주소는 6시간) */
    var me = X, a;
    if (X.v !== 'doc' || !X.f || Date.now() - X.sat < 18000000) return;
    sign([X.f]).then(function (n) { if (X !== me || !n) return; svSet(); a = me.o.app.querySelector('.lds'); if (a) a.setAttribute('href', X.sv); });
  }

  /* ------------------------------------------------------------ 크게 보기 */
  function zoom(im, e) {
    var z, s, g, r, vw = w.innerWidth || 390, nw, fx, fy, y0;
    if (X.z) return;
    if (!im.getAttribute('src') || (im.complete && !im.naturalWidth)) { reimg(im); return; }
    r = im.getBoundingClientRect();
    fx = e && r.width ? (e.clientX - r.left) / r.width : 0.5; fy = e && r.height ? (e.clientY - r.top) / r.height : 0; y0 = e ? e.clientY : 0;
    nw = +im.getAttribute('width') || im.naturalWidth || 780;
    if (X.k !== 'doc') nw = vw < 700 ? vw * 1.7 : Math.min(vw - 24, r.width * 1.7);   /* 듣기 그림은 처음부터 큰 글자 = 두 배면 충분 */
    else nw = vw < 700 ? Math.max(vw * 1.7, Math.min(nw, vw * 2.4)) : Math.min(vw - 24, Math.max(nw, r.width * 1.5));
    z = X.z = D.createElement('div');
    z.className = 'lisz'; z.setAttribute('role', 'dialog'); z.setAttribute('aria-modal', 'true'); z.setAttribute('aria-label', '크게 보기');
    z.innerHTML = '<div class="lzs"><img alt=""></div><button class="lzx" type="button">닫기</button>';
    s = z.firstChild; g = s.firstChild;
    g.alt = im.alt; g.style.width = Math.round(nw) + 'px'; g.src = im.src;
    g.style.height = Math.round(nw * (+im.getAttribute('height') || 1) / (+im.getAttribute('width') || 1)) + 'px';
    z.addEventListener('click', function (ev) { if (ev.target === g || ev.target === s || ev.target === z.lastChild) back(); });
    X.zf = D.activeElement;
    D.body.appendChild(z);
    push('z');
    s.scrollLeft = fx * nw - vw / 2;
    s.scrollTop = fy * g.offsetHeight - y0;
    try { z.lastChild.focus({ preventScroll: true }); } catch (e2) { /* 없음 */ }
  }
  function unzoom() { var z = X.z; X.z = null; if (z && z.parentNode) z.parentNode.removeChild(z); if (X.zf && X.zf.focus) { try { X.zf.focus({ preventScroll: true }); } catch (e) { /* 없음 */ } } X.zf = null; }

  /* ------------------------------------------------------------ 안의 화면 기록: 기기 «뒤로» = 한 겹씩
     X.sub = 'r' 틀린 문항 · 'x' 해설지 · 'z' 크게 보기(겹치면 'xz') · 주소 = #l=<id>~xz */
  function base() { return (X.k === 'doc' ? '#d=' : '#l=') + X.id; }
  function push(c) { X.sub += c; X.o.push(base() + '~' + X.sub); }
  function pop() {   /* 맨 위 한 겹 닫음(그림만) */
    var c = X.sub.charAt(X.sub.length - 1);
    X.sub = X.sub.slice(0, -1);
    if (c === 'z') { unzoom(); return; }
    pause(); X.msg = '';
    if (X.d) save(false);
    drawRes(); smooth(X.cg ? 0 : X.y || 0); celGo();
  }
  function back() {
    if (!X) return;
    if (X.sub) { pop(); X.o.pop(base() + (X.sub ? '~' + X.sub : '')); return; }
    X.o.on.close();
  }
  /* class.html 의 주소 바뀜 · true = 여기서 다 함 */
  function hash(h) {
    var b, s;
    if (!X) return false;
    b = base(); h = String(h || '');
    if (h !== b && h.indexOf(b + '~') !== 0) return false;
    s = h.length > b.length ? h.slice(b.length + 1) : '';
    if (s === X.sub) return true;
    if (X.sub.indexOf(s) === 0) { while (X.sub.length > s.length) pop(); return true; }
    X.o.swap(b + (X.sub ? '~' + X.sub : ''));   /* «앞으로» = 지금 화면 그대로 */
    return true;
  }

  /* ------------------------------------------------------------ 누름 */
  function click(e) {
    var n = e.target, a, i;
    if (!X) return;
    while (n && n !== D && !(n.getAttribute && n.getAttribute('data-l'))) n = n.parentNode;
    if (!n || n === D || !X.o.app.contains(n)) return;
    a = n.getAttribute('data-l');
    if (a === 'sv') { i = $('ldN'); if (i) i.textContent = X.o.note(); return; }
    e.preventDefault();
    if (X.v === 'q' && late() && !/^(back|play|redo)$/.test(a)) return;
    if (a === 'back') back();
    else if (a === 'again') { X.sub = ''; if (X.k === 'doc') docLoad(); else lisLoad(); }
    else if (a === 'z') { if (!(n.parentNode && /(^| )lxp( |$)/.test(n.parentNode.className) && tapX(n.parentNode, e))) zoom(n, e); }
    else if (a === 'sb') hop(-1);
    else if (a === 'sp') speed();
    else if (a === 'bl') blToggle();
    else if (a === 'bk') n.className = 'lbk on';
    else if (a === 'xg') { i = $('lsX' + X.xk) || $('lsX' + (X.xk - 1)); if (i) glide(i.getBoundingClientRect().top + (w.pageYOffset || 0) - 12); }
    else if (a === 'play') { i = X.v !== 'q' && !playing(); press(); if (i) eye(); }
    else if (a === 'redo') { X.due = null; play(X.at[X.cur], 0); }
    else if (a === 'img') { i = n.im; if (i && n.parentNode) { n.parentNode.replaceChild(i, n); reimg(i); } }
    else if (a === 'go') go();
    else if (a === 'left') cell(nextEmpty(-1));
    else if (a === 'end') grade();
    else if (a === 'rt') rtOpen(null);
    else if (a === 'next') rtNext();
    else if (a === 'xs') xsOpen(null);
    else if (/^p[1-5]$/.test(a)) pick(+a.charAt(1));
    else if (/^n\d+$/.test(a)) cell(+a.slice(1));
    else if (/^c\d+$/.test(a)) { i = +a.slice(1); if (X.pick[i] === X.ans[i]) { if (X.xs[i]) xsOpen(i); } else rtOpen(i); }
  }
  /* 가는 줄: 누르거나 끌어 듣는 자리 옮기기 */
  function barT(e) {   /* 푸는 동안 = 처음부터 끝까지 · 채점한 뒤 = 그 문항만 */
    var r = $('lsK').getBoundingClientRect(), k, f = (e.clientX - r.left) / Math.max(1, r.width);
    if (X.v === 'q') return Math.max(0, Math.min(X.dur - 1, f * X.dur));
    k = kk(); return a0(k) + Math.max(0, Math.min(0.995, f)) * (e1(k) - a0(k));
  }
  function down(e) {
    var k = X && $('lsK');
    if (!k || !k.contains(e.target) || (e.button != null && e.button > 0)) return;
    X.dr = barT(e); X.from = null; bar(X.dr);
    try { k.setPointerCapture(e.pointerId); } catch (e2) { /* 없음 */ }
    e.preventDefault();
  }
  function move(e) { if (X && X.dr != null) { X.dr = barT(e); bar(X.dr); } }
  function up(e) { if (X && X.dr != null) { var t = e.type === 'pointercancel' ? null : X.dr; X.dr = null; if (t != null) jump(t); else pTm(); } }
  function bar(t) { var k = kk(), z = X.v === 'q' ? 0 : a0(k), l = X.v === 'q' ? X.dur : e1(k) - z; $('lsU').style.width = ((t - z) * 100 / Math.max(1, l)).toFixed(2) + '%'; $('lsT').textContent = mmss(t - z); }
  function jump(t) {
    X.from = null; X.due = null; X.hr = 1;
    if (X.v !== 'q') X.stop = e1(kk());
    seek(t); X.pi = itemAt(t);
    if (X.v === 'q' && !same(X.pi, X.cur)) show(X.pi, 1); else { pPl(); pTm(); }
  }
  function key(e) {
    var t = e.target, b = t && /^(BUTTON|A|INPUT|TEXTAREA|SELECT)$/.test(t.tagName);
    if (!X || e.altKey || e.ctrlKey || e.metaKey) return;
    if (X.z) { if (e.key === 'Escape') back(); return; }
    if (X.k !== 'lis' || (X.v !== 'q' && X.v !== 'rt' && (X.v !== 'xs' || !$('lbS')))) return;
    if (/^[1-5]$/.test(e.key)) { if (X.v !== 'xs') pick(+e.key); return; }
    if (t && t.id === 'lsK' && (e.key === 'ArrowLeft' || e.key === 'ArrowRight')) { e.preventDefault(); if (X.v === 'q') jump(Math.max(0, Math.min(X.dur - 1, X.t + (e.key === 'ArrowLeft' ? -5 : 5)))); else jump(Math.max(a0(kk()), Math.min(e1(kk()) - 0.5, X.t + (e.key === 'ArrowLeft' ? -5 : 5)))); return; }
    if (X.v !== 'q' && !(b && t.tagName !== 'BUTTON') && (e.key === 'ArrowLeft' || e.key === 'ArrowRight')) { e.preventDefault(); hop(e.key === 'ArrowLeft' ? -1 : 1); return; }
    if (e.key === ' ' && !b) { e.preventDefault(); press(); }
    if (e.key === 'Enter' && !b && X.v === 'q' && nx() >= 0) { e.preventDefault(); go(); }
  }
  function hide() { if (X && X.k === 'lis' && X.r) { if (X.sd) { X.sd = false; X.d = true; } lput(); save(true); } }
  D.addEventListener('click', click);
  D.addEventListener('keydown', key);
  D.addEventListener('pointerdown', down);
  D.addEventListener('pointermove', move);
  D.addEventListener('pointerup', up);
  D.addEventListener('pointercancel', up);
  D.addEventListener('visibilitychange', function () { if (!X) return; if (D.visibilityState === 'hidden') hide(); else if (X.k === 'doc') svNew(); else if (playing()) wake(true); });
  w.addEventListener('pagehide', hide);
  function hand() { if (X) X.us = Date.now(); }   /* 손으로 화면을 움직임 = 따라가기를 잠깐 쉼 */
  D.addEventListener('touchmove', hand, { passive: true });
  D.addEventListener('wheel', hand, { passive: true });
  w.addEventListener('scroll', function () { if (!X || X.v !== 'xs' || X.sw1) return; var me = X; X.sw1 = setTimeout(function () { me.sw1 = 0; if (X === me) xsSee(); }, 120); }, { passive: true });

  /* ------------------------------------------------------------ 열고 닫기
     o = {kind 'lis'|'doc', id, key, title, api(L), app, esc, net(), note(), ios(), hold(n), sess(), stage(on), drawn(),
          push(h) 기록 쌓기, pop(h) 한 겹 뒤로, swap(h) 바꿔치기, on: {close(), gone(r) → 처리했으면 true, me(id, me), seen(id)}} */
  function open(o) {
    close();
    css();
    X = { o: o, k: o.kind, id: String(o.id), v: '', r: null, url: {}, im: {}, seen: [], pick: [], fix: [], c: [], cv: 0, sq: 0, fl: 0, lat: 0, nat: 0, n: 0, dur: 0, t: 0, cur: 0, pi: 0, last: -1, sat: Date.now(), sub: '', stop: 0, want: null, from: null, due: null };
    if (X.k === 'doc') docLoad(); else lisLoad();
    return true;
  }
  function close() {
    var me = X, a;
    if (!me) return;
    if (me.k === 'lis' && me.r) { hide(); me.o.on.me(me.id, meNow()); }
    if (me.tm) clearTimeout(me.tm);
    if (me.mv) clearTimeout(me.mv);
    if (me.cu) clearTimeout(me.cu);
    if (me.sw1) clearTimeout(me.sw1);
    wake(false);
    if (me.z) unzoom();
    X = null;
    a = me.au; me.au = null;
    if (a) { try { a.pause(); a.removeAttribute('src'); a.load(); } catch (e) { /* 없음 */ } mediaOff(); }
    if (me.k === 'doc' && me.o.stage) me.o.stage(false);
  }
  w.LecLis = { open: open, close: close, hash: hash, isOpen: function () { return !!X; }, id: function () { return X ? X.k + ':' + X.id : ''; } };
})(window);
