# -*- coding: utf-8 -*-
"""히즈클래스 «막힌 곳» 셈의 단위 시험 · 연습 서버(class-mock-omr.js)의 LecMock.omr.why 를 바로 부름
python _check/class_omr_why.py            (전부)
python _check/class_omr_why.py 시간 실수   (이름이 든 것만)
- 이름: 갈래 · 걸음 · 시간 · 밀림 · 모두 · 어휘칸 · 기록
- 카드와 답안은 여기서 지어낸 것뿐 · 서버의 lec__omr_stk · lec__omr_pace · lec__omr_slip · lec__omr_why 도 같은 답이 나와야 함
"""
import sys, os, json
sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from class_li_e2e import Run
OK = [0, 0]

# 정답은 모두 1번 · 문항마다 유형을 골라 붙인 지어낸 카드
PRE = r"""const W = LecMock.omr.why, Q = LecMock.omr.Q, R = [];
const same = (a, b) => JSON.stringify(a === undefined ? null : a) === JSON.stringify(b === undefined ? null : b), ck = (m, a, b) => R.push([same(a, b) ? 1 : 0, m, JSON.stringify(a), JSON.stringify(b)]);
const J = x => Object.assign({ s: ['One reads books.', 'Two write notes.'], k: [0], kn: 0, kv: [['a', '뜻', '가', 'look', '나', '*'], ['b', '뜻', '가', '', '나', 'alike']], km: ['바른 뜻', '뜻 하나', 1, '뜻 둘', 2, 4], ol: [0, 1, 2, 3, 4], e: '해설',
  gl: { 'read|reads': '읽다', 'book|books': '책', note: '쪽지', write: '쓰다', two: '둘', one: '.하나', kim: '.' } }, x || {});
/* 문항 1~45 · ty[번호] 로 유형 · no 카드 없는 번호 · j[번호] 카드의 바뀐 칸 */
const KEY = (ty, x) => { x = x || {}; const k = Object.assign({ id: 'z', kd: 'mock', rk: 'zz', grade: '고1', no1: 1, n: 45, ans: Array(45).fill('1'), ty: Array(45).fill('').map((_, i) => (ty || {})[i + 1] || (i < 17 ? 'L01' : 'R04')), p3: [], mins: 70 }, x.k || {});
  Q.zz = {}; for (let n = 18; n <= 45; n++) if (!(x.no || []).includes(n)) Q.zz[n] = { ty: k.ty[n - 1], a: 1, j: J((x.j || {})[n]) }; return k; };
const NOS = (a, b) => Array.from({ length: b - a + 1 }, (_, i) => a + i), HW = (nos, mins, x) => Object.assign({ id: 'h', key: 'z', nos: nos, mins: mins === undefined ? 70 : mins, class_ids: [], due_on: null }, x || {});
/* 답안: 모두 1번(맞음) · 90초에 하나씩 · pick[번호] 로 바꿈 */
const TRY = (o, x) => { x = x || {}; const n = o.nos.length, g = x.gap || 90, t = { pick: Array(n).fill(1), fp: null, flag: Array(n).fill(0), at: Array.from({ length: n }, (_, i) => g * (i + 1)), lp: Array(n).fill(-1), clk: true, used: 0, fix: {}, graded_at: '2026-12-30T00:00:00Z', pz: 0 };
  for (const q in x.pick || {}) t.pick[o.nos.indexOf(+q)] = x.pick[q]; t.fp = t.pick.slice(); for (const q in x.fp || {}) t.fp[o.nos.indexOf(+q)] = x.fp[q]; for (const q in x.at || {}) t.at[o.nos.indexOf(+q)] = x.at[q]; for (const q in x.lp || {}) t.lp[o.nos.indexOf(+q)] = x.lp[q];
  t.pick.forEach((v, i) => { if (!v) t.at[i] = -1; }); if (x.fix) t.fix = x.fix; t.used = x.used === undefined ? Math.max(...t.at) : x.used; if (x.clk === false) t.clk = false; return t; };
const ALL = (o, k, t) => W.all(o, k, t, W.res(LecMock.db(), o, k, t)), A = (x) => Object.assign({ p: 1, e: 1, l: [] }, x || {});
"""

T = {}
T['갈래'] = r"""const TY = { 18: 'R04', 19: 'R03', 20: 'R12', 21: 'R09', 22: 'R11', 23: 'R13', 24: 'R14', 25: 'R18', 26: 'R15', 27: 'R16', 28: 'R17', 29: 'R20', 30: 'R21', 31: 'R08', 32: 'R10', 33: 'R05', 34: 'R19' };
const k = KEY(TY, { no: [40], j: { 22: { fs: 2, f: { t: 'x', p: '까닭' }, kn: null, kv: null, km: null, ol: null }, 35: { ol: null } } }), s = (n, x) => W.stuck(k, n, A(x)), five = ['book', 'read', 'note', 'write', 'two'], V = { w: [0, 0], m: 0 };
/* 어휘 넷 */
ck('어휘 다섯 = 모르는 어휘 5개 이상', s(19, { l: five }), 'v1'); ck('어휘 넷 · 맞음 = 어휘 탓이 아님', s(19, { l: five.slice(0, 4) }), '='); ck('어휘 다섯 = 답이 맞아도', s(19, { l: five, p: 1, e: 1 }), 'v1'); ck('어휘 다섯이 어법보다 먼저', s(22, { l: five, e: null, v: [0, 0] }), 'v1');
ck('핵심 문장의 어휘 하나 = 핵심 어휘 모름', s(19, { l: ['*read'] }), 'v2'); ck('핵심 문장 밖의 어휘 하나 · 맞음 = 아님', s(19, { l: ['note'] }), '='); ck('핵심 어휘 하나 + 다섯 = 5개 이상이 먼저', s(19, { l: five.map((x, i) => (i ? '' : '*') + x) }), 'v1');
ck('뜻을 비슷한 꼴의 뜻으로 고름 = 혼동 어휘', s(19, { p: 2, w: [1, 0] }), 'v3'); ck('다른 뜻으로 고름 = 다의어', s(19, { p: 2, w: [2, 0] }), 'v4'); ck('둘째 어휘의 꼬리표도', s(19, { p: 2, w: [0, 2] }), 'v3'); ck('꼬리표 없는 틀린 뜻 = 핵심 어휘 모름', s(19, { p: 2, w: [0, 1] }), 'v2'); ck('모르겠어요 = 핵심 어휘 모름', [s(19, { p: 2, w: [3, 0] }), s(19, { p: 2, w: [0, 3] })], ['v2', 'v2']); ck('둘 다 틀림 = 첫 어휘의 것', s(19, { p: 2, w: [2, 2] }), 'v4');
/* 구문 넷 */
ck('문장 뜻 첫째 틀린 것 = 그 이름표', s(19, { p: 2, w: [0, 0], m: 1 }), 's1'); ck('둘째 틀린 것', s(19, { p: 2, w: [0, 0], m: 2 }), 's2'); ck('모르겠어요 = 카드의 큰 이름표', s(19, { p: 2, w: [0, 0], m: 3 }), 's4'); ck('구문이 «한 곳 더»보다 먼저', s(19, { p: 1, e: 0, w: [0, 0], m: 1 }), 's1'); ck('어휘가 구문보다 먼저', s(19, { p: 2, w: [1, 0], m: 1 }), 'v3');
ck('어법: 답을 틀림', s(22, { p: 2, e: null }), 's2'); ck('어법: 바른 꼴을 틀림', s(22, { e: null, v: [0, 1] }), 's2'); ck('어법: 까닭을 틀림', s(22, { e: null, v: [1, 0] }), 's2'); ck('어법: 모두 맞음', s(22, { e: null, v: [1, 1] }), '='); ck('어법: 답은 맞고 두 걸음은 아직 = 말하지 않음', s(22, { e: null }), null); ck('어법: 어휘 넷은 그대로 구문', s(22, { p: 2, e: null, l: five.slice(0, 4) }), 's2');
const k2 = KEY(TY, { j: { 22: { f: null, kn: null, kv: null, km: null } } }); ck('어법: 까닭 이름이 없는 카드 = 갈래만', W.stuck(k2, 22, A({ p: 2, e: null })), 's'); ck('어법: 두 걸음이 없는 카드 · 맞음', W.stuck(k2, 22, A({ e: null })), '='); KEY(TY, { no: [40], j: { 22: { fs: 2, f: { t: 'x', p: '까닭' }, kn: null, kv: null, km: null, ol: null }, 35: { ol: null } } });
/* 논리 셋 */
ck('한 곳 더를 틀림 · 답은 맞음 = 요지 놓침', s(19, Object.assign({ e: 0 }, V)), 'l1'); ck('한 곳 더를 틀림 · 답도 틀림', s(19, Object.assign({ e: 0, p: 2 }, V)), 'l1'); ck('흐름 문항 여섯 유형 = 전개 구조 놓침', [20, 26, 27, 28, 29, 30].map(n => s(n, Object.assign({ e: 0, p: 2 }, V))), Array(6).fill('l2')); ck('흐름 문항: 한 곳 더는 맞고 답을 틀림', [20, 26, 27, 28, 29, 30].map(n => s(n, Object.assign({ p: 2 }, V))), Array(6).fill('l2')); ck('함축 · 빈칸 둘 · 요약: 답을 틀림 = 속뜻 놓침', [18, 23, 24, 25].map(n => s(n, Object.assign({ p: 2 }, V))), Array(4).fill('l3')); ck('  한 곳 더를 틀렸으면 요지 놓침', [18, 23, 24, 25].map(n => s(n, Object.assign({ e: 0, p: 2 }, V))), Array(4).fill('l1'));
/* 보기 넷 */
ck('고른 보기의 이름 넷', [2, 3, 4, 5].map(p => s(19, Object.assign({ p: p }, V))), ['o1', 'o2', 'o3', 'o4']); ck('보기 이름이 없는 카드 = 갈래만', s(35, Object.assign({ p: 2 }, V)), k.ty[34] === 'R04' ? 'l3' : 'o'); ck('도표 · 일치 · 안내문 = 글과 반대인 말', [21, 31, 32].map(n => s(n, Object.assign({ p: 2 }, V))), ['o3', 'o3', 'o3']); ck('답을 «모르겠어요» · 다른 것은 다 앎 = 보기(이름 없음)', s(19, Object.assign({ p: 0 }, V)), 'o');
/* 끝까지 안 물은 것 · 카드 없음 · 옛 꼴 */
ck('맞음 · 한 곳 더도 맞음', s(19, {}), '='); ck('틀림 · 아직 어휘를 안 물음 = 말하지 않음', [s(19, { p: 2 }), s(19, { e: 0 })], [null, null]); ck('카드 없음: 맞음 / 틀림', [s(40, { e: null }), s(40, { p: 2, e: null })], ['=', null]); ck('카드 없음 = 어휘를 세지 않음', s(40, { p: 2, e: null, l: five }), null); ck('듣기: 맞음 / 틀림', [s(5, { e: null }), s(5, { p: 2, e: null })], ['=', null]);
const O = (n, x) => W.stuck(k, n, Object.assign({ p: 1, e: 1 }, x)); ck('옛 꼴: 어휘 셋 가운데 둘 틀림 = 핵심 어휘 모름', O(19, { v: [0, 0, 1] }), 'v2'); ck('옛 꼴: 하나 틀림 = 아님', O(19, { v: [0, 1, 1] }), '='); ck('옛 꼴: 셋 다 맞고 문장을 틀림', O(19, { e: 0, v: [1, 1, 1] }), 'l1'); ck('옛 꼴: 문장은 맞고 답을 틀림', O(19, { p: 4, v: [1, 1, 1] }), 'o3'); ck('옛 꼴: 어휘를 안 물었던 것', O(19, { p: 4, v: null }), 'o3'); ck('옛 꼴: 어법', [O(22, { e: null, v: [1, 0] }), O(22, { e: null, v: [1, 1] })], ['s2', '=']);
"""
T['걸음'] = r"""const k = KEY({ 19: 'R03', 20: 'R12', 21: 'R09', 22: 'R11', 23: 'R01' }, { no: [40], j: { 22: { fs: 1, kn: null, kv: null, km: null } } }), F = (n, x) => W.fix(k, n, A(x)), N = f => f.n ? 1 : 0;
ck('다시 고르기: 둘 다 맞음 = 끝', F(19), { p: 1, e: 1, l: [] }); ck('  답을 틀림 = 이어서', N(F(19, { p: 2 })), 1); ck('  한 곳 더를 틀림 = 이어서', N(F(19, { e: 0 })), 1); ck('  모르겠어요 = 이어서', N(F(19, { p: 0 })), 1); ck('  어휘 다섯 = 끝', N(F(19, { p: 2, l: ['book', 'read', 'note', 'write', 'two'] })), 0); ck('  핵심 어휘 하나 = 끝', N(F(19, { p: 2, l: ['*read'] })), 0); ck('  카드 없음 · 듣기 · 어법 = 끝', [N(F(40, { p: 2, e: null })), N(F(5, { p: 2, e: null })), N(F(22, { p: 2, e: null }))], [0, 0, 0]);
const S = (n, x, ...y) => { const f = F(n, x), r = y.map(z => W.stp(k, n, f, z)); return [f, r]; };
ck('어휘를 틀림 = 끝 · 문장 뜻은 안 적힘', S(19, { p: 2 }, { w: [1, 0], m: 0 }), [{ p: 2, e: 1, l: [], w: [1, 0] }, [true]]); ck('어휘는 맞고 문장 뜻이 없음 = 안 받음', S(19, { p: 2 }, { w: [0, 0] })[1], [false]); ck('문장 뜻을 틀림 = 끝', N(S(19, { p: 2 }, { w: [0, 0], m: 1 })[0]), 0); ck('논리 · 근거를 쓰는 유형 = 근거가 남음', N(S(19, { e: 0 }, { w: [0, 0], m: 0 })[0]), 1); ck('논리 · 근거를 안 쓰는 유형(목적 · 흐름) = 끝', [N(S(23, { e: 0 }, { w: [0, 0], m: 0 })[0]), N(S(20, { e: 0 }, { w: [0, 0], m: 0 })[0])], [0, 0]); ck('보기 = 근거를 안 물음', N(S(19, { p: 2 }, { w: [0, 0], m: 0 })[0]), 0);
ck('근거까지 = 끝', S(19, { e: 0 }, { w: [0, 0], m: 0 }, { g: ' 가  나 ', k: 1 }), [{ p: 1, e: 0, l: [], w: [0, 0], m: 0, g: '가 나', k: 1 }, [true, true]]); ck("근거 «모르겠어요» = '' 로 끝", N(S(19, { e: 0 }, { w: [0, 0], m: 0 }, { g: '' })[0]), 0); ck('근거를 어휘보다 먼저 = 안 받음', S(19, { e: 0 }, { g: '가' })[1], [false]); ck('어휘를 두 번 = 첫 것이 남음', S(19, { e: 0 }, { w: [0, 0], m: 0 }, { w: [1, 1] }), [{ p: 1, e: 0, l: [], w: [0, 0], m: 0, n: 1 }, [true, false]]); ck('끝난 것에는 더 못 적음', S(19, {}, { w: [0, 0], m: 0 })[1], [false]); ck('백 자에서 자름', S(19, { e: 0 }, { w: [0, 0], m: 0 }, { g: '가'.repeat(130) })[0].g.length, 100);
ck('엉뚱한 값 = 안 받음', [{ w: [0] }, { w: [0, 4], m: 0 }, { w: [0, 0, 0], m: 0 }, { w: '00', m: 0 }, { w: [0, 0], m: 4 }, { w: [0, 0], m: -1 }, {}].map(y => S(19, { p: 2 }, y)[1][0]), Array(7).fill(false)); ck('어법 두 걸음 = 처음 한 번만', S(22, { p: 1, e: null }, { v: [1, 0] }, { v: [1, 1] }), [{ p: 1, e: null, l: [], v: [1, 0] }, [true, false]]);
ck('옛 꼴(어휘 칸 없이 셋과 근거) = 한 번에 끝', W.fix(k, 19, { p: 2, e: 0, v: [1, 0, 1], g: '옛 근거', k: 0 }), { p: 2, e: 0, k: 0, v: [1, 0, 1], g: '옛 근거' }); ck('옛 꼴: 근거를 안 쓰는 유형에는 안 적힘', 'g' in W.fix(k, 23, { p: 2, e: 0, v: [1, 0, 1], g: '옛 근거' }), false);
"""
T['어휘칸'] = r"""const k = KEY({ 19: 'R03' }), F = l => W.fix(k, 19, { p: 1, e: 1, l: l }).l;
ck('세는 말만 · 이름과 기능어는 빠짐', F(['book', 'one', 'kim', 'note']), ['book', 'note']); ck('꼴이 다른 것 = 뜻 풀이의 첫 꼴로 적힌 것만', F(['reads', 'read']), ['read']); ck('같은 말 두 번 = 한 번', F(['book', 'book', '*book']), ['book']); ck('없는 말 · 글자가 아닌 것', F(['zzz', 3, null, {}, ['book'], '']), []); ck('마흔 개까지만 읽음', F([...Array(40).fill('zzz'), 'book']), []); ck('핵심 표시는 남음', F(['*read', 'book']), ['*read', 'book']); ck('못된 이름(__proto__ 등)', F(['__proto__', 'constructor', 'toString']), []);
ck('기능어 다섯을 보내도 어휘 탓이 아님', W.stuck(k, 19, W.fix(k, 19, { p: 1, e: 1, l: ['one', 'kim', 'one', 'kim', 'one'] })), '=');
"""
T['시간'] = r"""const k = KEY(), o = HW(NOS(18, 45), 60), P = x => W.pace(o, k, TRY(o, x)), OF = (n, x) => P(x).q[n];
/* 스물여덟 문항 · 90초씩 = 2520초 · 제한 3600초 */
ck('남긴 시간 180초 = 시간 · 181초 = 실수', [P({ used: 3420 }).b, P({ used: 3419 }).b], ['t2', 'm']); ck('시계 없이 푼 것 = 갈래만', P({ clk: false }), { b: 't', q: {} }); ck('시간이 없는 과제 = 남긴 시간을 안 봄', W.pace(HW(NOS(18, 45), null), k, TRY(o, { used: 100 })).b, 't2');
/* 짧은 문항의 문턱: 가운데값 90 → 22.5초 · 가운데값 40 → 15초 */
const sh = (g, s) => { const at = {}; for (let n = 30; n <= 45; n++) at[n] = g * (n - 18) + s; at[30] = g * 12 + s; for (let n = 31; n <= 45; n++) at[n] = g * 12 + s + g * (n - 30); return { gap: g, at: at }; };
ck('가운데값 90: 22초 = 서둘러 고름 · 23초 = 아님', [OF(30, Object.assign(sh(90, 22), { used: 3420 })), OF(30, Object.assign(sh(90, 23), { used: 3420 }))], ['m3', undefined]); ck('가운데값 40: 14초 = 서둘러 · 15초 = 아님(바닥 15초)', [OF(30, Object.assign(sh(40, 14), { used: 3420 })), OF(30, Object.assign(sh(40, 15), { used: 3420 }))], ['m3', undefined]);
/* 한 묶음 = 10초 안에 이어 누른 것 */
const two = d => ({ at: { 30: 90 * 13 - d }, used: 3420 }); ck('10초 안에 둘을 이어 누름 = 한 묶음이라 나눠 셈', OF(31, { at: { 31: 90 * 13 + 10 }, used: 3420 }), undefined); ck('11초 = 따로 · 서둘러 고름', OF(31, { at: { 31: 90 * 13 + 11 }, used: 3420 }), 'm3');
/* 막판에 몰아 고름: 제한 3600초의 마지막 180초 */
const last = (t0, n) => { const at = {}; for (let i = 0; i < n; i++) at[45 - n + 1 + i] = t0 + 12 * i; return at; };
ck('마지막 180초 안에 몰아 고름 = 시간', [44, 45].map(n => OF(n, { at: last(3500, 4), used: 3580 })), ['t', 't']); ck('마지막 180초 앞이면 서둘러 고름', [44, 45].map(n => OF(n, { at: last(3360, 4), used: 3580 })), ['m3', 'm3']); ck('  꼭 180초 앞 = 막판', OF(45, { at: { 44: 3408, 45: 3420 }, used: 3580 }), 't'); ck('  181초 앞 = 서둘러', OF(45, { at: { 44: 3407, 45: 3419 }, used: 3580 }), 'm3');
/* 잴 수 없는 것 */
ck('독해 다섯 문항만 고름 = 갈래만 · 여섯이면 셈', [5, 6].map(n => { const pk = {}; for (let i = 18 + n; i <= 45; i++) pk[i] = 0; return P({ pick: pk, used: 3420 }).b; }), ['t', 't2']); const at0 = {}; for (let n = 18; n <= 45; n++) at0[n] = 3000 + (n - 18) * 2; ck('종이에 풀고 한꺼번에 적음 = 갈래만', P({ at: at0, used: 3420 }), { b: 't', q: {} }); ck('가운데값 14초 = 갈래만 · 15초 = 셈', [P({ gap: 14, used: 3420 }).b, P({ gap: 15, used: 3420 }).b], ['t', 't2']);
/* 오래 쓴 문항: 가운데값 90 → 225초부터 · 넘친 것이 (빈칸 수 x 가운데값)의 절반 이상 */
const big = (s, b) => { const at = {}, pk = {}; for (let n = 25; n <= 45; n++) at[n] = 90 * 7 + s + 90 * (n - 25); for (let i = 0; i < b; i++) pk[45 - i] = 0; return P({ at: at, pick: pk, used: 3420 }).b; };
ck('한 문항 224초 = 전체가 느림 · 225초 = 한 문항에 오래 씀', [big(224, 1), big(225, 1)], ['t2', 't1']); ck('빈칸 셋이면 135초 넘침으로 꼭 절반 = 한 문항 · 넷이면 전체', [big(225, 3), big(225, 4)], ['t1', 't2']); ck('오래 쓴 문항이 없음 = 전체가 느림', P({ pick: { 45: 0 }, used: 3420 }).b, 't2');
/* 듣기는 빼고 셈 */
const o2 = HW(NOS(1, 45), 70), lis = {}; for (let n = 1; n <= 17; n++) lis[n] = 60 * n; for (let n = 18; n <= 45; n++) lis[n] = 1020 + 90 * (n - 17); lis[10] = 541; const z = W.pace(o2, k, TRY(o2, { at: lis, used: 4100 })); ck('듣기를 빨리 누른 것 = 서둘러 고름이 아님', [z.q[10], z.b], [undefined, 't2']);
"""
T['밀림'] = r"""const A2 = [2, 4, 1, 5, 3, 2, 4, 1, 5, 3], o = HW(NOS(18, 45)), k = KEY(null, { k: { ans: Array.from({ length: 45 }, (_, i) => String(A2[i % 10])) } }), at = n => +k.ans[n - 1], Z = (a, b, s, x) => { const p = {}; for (let n = 18; n <= 45; n++) p[n] = at(n); for (let n = a; n <= b; n++) p[n] = at(n + s); Object.assign(p, x || {}); return Object.keys(W.slip(o, k, TRY(o, { pick: p }))).map(Number); };
ck('다섯 문항을 한 칸씩 밀려 적음', Z(25, 29, 1), [25, 26, 27, 28, 29]); ck('네 문항 = 아님', Z(25, 28, 1), []); ck('거꾸로 밀림', Z(25, 29, -1), [25, 26, 27, 28, 29]); ck('두 칸 밀림 = 안 봄', Z(25, 30, 2), []); ck('마지막 번호 45 까지(다음 번호가 없음)', Z(40, 44, 1), [40, 41, 42, 43, 44]); ck('가운데 하나가 다르면 끊김', Z(25, 30, 1, { 27: at(28) % 5 + 1 === at(27) ? (at(28) + 1) % 5 + 1 : at(28) % 5 + 1 }), []); ck('비운 문항에서 끊김', Z(25, 30, 1, { 27: 0 }), []);
/* 다섯 가운데 넷이 틀림 = 셈 · 셋이면 아님(같은 답이 이어져 우연히 맞은 것) */
const kk = (a) => KEY(null, { k: { ans: Array.from({ length: 45 }, (_, i) => String(a[i + 1] || A2[i % 10])) } }), Y = (a, m) => { const q = kk(a), p = {}; for (let n = 18; n <= 45; n++) p[n] = +q.ans[n - 1]; for (let n = 25; n <= 29; n++) p[n] = +q.ans[n]; const r = Object.keys(W.slip(o, q, TRY(o, { pick: p }))).map(Number); return r; };
ck('이어진 다섯 가운데 넷 틀림 = 틀린 것만', Y({ 25: 1, 26: 1, 27: 2, 28: 3, 29: 4, 30: 5, 24: 3, 31: 2 }), [26, 27, 28, 29]); ck('이어진 다섯 가운데 셋 틀림 = 아님', Y({ 25: 1, 26: 1, 27: 1, 28: 3, 29: 4, 30: 5, 24: 3, 31: 2 }), []);
const k3 = kk({ 27: '1,2' }), p3 = {}; for (let n = 18; n <= 45; n++) p3[n] = +k3.ans[n - 1][0]; for (let n = 25; n <= 29; n++) p3[n] = +k3.ans[n][0]; ck('답이 둘인 문항 = 거기서 끊김', Object.keys(W.slip(o, k3, TRY(o, { pick: p3 }))), []);
const o4 = HW([18, 20, 22, 24, 26, 28, 30]), q4 = kk({}), p4 = {}; o4.nos.forEach(n => { p4[n] = +q4.ans[n]; }); ck('번호가 이어지지 않는 과제 = 안 봄', Object.keys(W.slip(o4, q4, TRY(o4, { pick: p4 }))), []);
"""
T['모두'] = r"""const TY = { 19: 'R03', 21: 'R09', 22: 'R11', 23: 'R05' }, k = KEY(TY, { no: [40], j: { 22: { fs: 1, kn: null, kv: null, km: null, ol: null }, 35: { ol: null } } }), o = HW(NOS(18, 45), 60), OKF = { p: 1, e: 1, l: [] };
const G = (n, x, o2) => ALL(o2 || o, k, TRY(o2 || o, Object.assign({ used: 3420 }, x, { fix: Object.assign({ [n]: OKF }, x.fix || {}) })))[n];
ck('다시 안 푼 문항 = 없음', ALL(o, k, TRY(o, { pick: { 19: 2 } })), {}); ck('물을 것이 남은 문항 = 없음', ALL(o, k, TRY(o, { pick: { 19: 2 }, fix: { 19: { p: 2, e: 1, l: [], n: 1 } } })), {}); ck('맞은 문항은 안 들어감', ALL(o, k, TRY(o, { fix: { 19: { p: 2, e: 0, l: [], w: [0, 0], m: 0, g: '' } } })), {});
ck('다시 풀며 막힌 것이 먼저', G(19, { pick: { 19: 0 }, fix: { 19: { p: 2, e: 1, l: ['*read'] } } }), 'v2'); ck('빈칸 = 시간', G(19, { pick: { 19: 0 } }), 't2'); ck('빈칸 · 3분 넘게 남기고 냄 = 실수', G(19, { pick: { 19: 0 }, used: 3000 }), 'm'); ck('빈칸 · 시계 없음 = 시간(갈래만)', G(19, { pick: { 19: 0 }, clk: false }), 't'); ck('카드 없는 빈칸도 시간', G(40, { pick: { 40: 0 }, fix: { 40: { p: 1, e: null, l: [] } } }), 't2');
const oL = HW(NOS(1, 45), 70), kl = { used: 4100, fix: { 5: { p: 1, e: null, l: [] } } }; ck('듣기의 빈칸 = 말하지 않음', ALL(oL, k, TRY(oL, Object.assign({ pick: { 5: 0 } }, kl)))[5], undefined); ck('듣기를 틀리고 다시 맞음 = 말하지 않음(카드 없음)', ALL(oL, k, TRY(oL, Object.assign({ pick: { 5: 3 } }, kl)))[5], undefined); ck('듣기도 맞은 답을 고친 것은 앎', ALL(oL, k, TRY(oL, Object.assign({ pick: { 5: 3 }, fp: { 5: 1 } }, kl)))[5], 'm1');
ck('맞은 답을 고침', G(19, { pick: { 19: 2 }, fp: { 19: 1 } }), 'm1'); ck('틀린 답에서 틀린 답으로', G(19, { pick: { 19: 2 }, fp: { 19: 3 } }), 'o1'); ck('첫 답이 없는 옛 기록', ALL(o, k, Object.assign(TRY(o, { pick: { 19: 2 }, used: 3420, fix: { 19: OKF } }), { fp: null }))[19], 'o1');
ck('서둘러 고름', G(23, { pick: { 23: 2 }, at: { 23: 90 * 5 + 12 } }), 'm3'); ck('맞은 답을 고친 것이 서둘러 고름보다 먼저', G(23, { pick: { 23: 2 }, fp: { 23: 1 }, at: { 23: 90 * 5 + 12 } }), 'm1'); ck('막판에 몰아 고름 = 시간', G(45, { pick: { 45: 2 }, gap: 130, at: { 45: 3522 }, used: 3590 }), 't2');
ck('시험 때 고른 보기의 이름 넷', [2, 3, 4, 5].map(p => G(19, { pick: { 19: p } })), ['o1', 'o2', 'o3', 'o4']); ck('일치 문항 = 글과 반대인 말', G(21, { pick: { 21: 2 } }), 'o3'); ck('보기 이름이 없음 = 실수(갈래만)', [G(35, { pick: { 35: 2 } }), G(22, { pick: { 22: 2 }, fix: { 22: { p: 1, e: null, l: [], v: [1, 1] } } })], ['m', 'm']); ck('카드 없음 · 다시 맞음 = 말하지 않음', G(40, { pick: { 40: 2 }, fix: { 40: { p: 1, e: null, l: [] } } }), undefined); ck('카드 없음 · 다시 틀림 = 말하지 않음', G(40, { pick: { 40: 2 }, fix: { 40: { p: 3, e: null, l: [] } } }), undefined);
/* 제한 시간을 넘김: 60분 = 3600초 */
const L = { gap: 130 };   /* 45번만 3640초에 고름 */
 ck('넘긴 뒤에 고른 것이 맞음 = 시간(다시 풀지 않아도)', ALL(o, k, TRY(o, L)), { 45: 't2' }); ck('제한 시간 안의 답도 맞으면 아님', ALL(o, k, TRY(o, Object.assign({}, L, { lp: { 45: 1 } }))), {}); ck('제한 시간 안에는 틀렸음 = 시간', ALL(o, k, TRY(o, Object.assign({}, L, { lp: { 45: 2 } }))), { 45: 't2' }); ck('꼭 제한 시간에 고른 것 = 안', ALL(o, k, TRY(o, { at: { 45: 3600 }, used: 3700 })), {});
ck('넘긴 뒤에 고른 것이 틀림 · 다시 맞음 = 시간(그때는 빈칸)', G(45, { pick: { 45: 2 }, gap: 130, used: 3640 }), 't2'); ck('  한 문항에 20분 가까이 쓰느라 넘김 = 한 문항에 오래 씀', G(45, { pick: { 45: 2 }, at: { 45: 3700 }, used: 3700 }), 't1'); ck('채점에서 뺀 문항 = 안 셈', ALL(o, Object.assign({}, k, { ans: k.ans.map((x, i) => i === 44 ? '-' : x) }), TRY(o, L)), {});
/* 밀려 적음이 맞은 답을 고침보다 먼저 */
const A2 = [2, 4, 1, 5, 3, 2, 4, 1, 5, 3], q = KEY(TY, { k: { ans: Array.from({ length: 45 }, (_, i) => String(A2[i % 10])) } }), pk = {}, fx = {}; for (let n = 18; n <= 45; n++) pk[n] = +q.ans[n - 1]; for (let n = 25; n <= 29; n++) { pk[n] = +q.ans[n]; fx[n] = { p: +q.ans[n - 1], e: 1, l: [] }; } const r = ALL(o, q, TRY(o, { pick: pk, fp: { 25: +q.ans[24] }, used: 3420, fix: fx })); ck('밀려 적음 = 다섯 모두 · 맞은 답을 고침보다 먼저', r, { 25: 'm2', 26: 'm2', 27: 'm2', 28: 'm2', 29: 'm2' });
"""
T['기록'] = r"""/* 연습 서버에 든 학생들의 기록 전부: 막힌 곳은 늘 정한 이름 가운데 하나 · 결과의 수와 어긋나지 않음 */
const d = LecMock.db(), good = /^(v[1-4]|s[1-4]?|l[1-3]|o[1-4]?|t[12]?|m[1-3]?)$/; let n = 0, w = 0, bad = [];
d.om.omr.forEach(o => { const k = d.om.key.find(k => k.id === o.key); Object.keys(d.om.tr).filter(i => i.split('|')[0] === o.id).forEach(i => { const t = d.om.tr[i]; if (!t.graded_at) return; const r = W.res(d, o, k, t), a = W.all(o, k, t, r); n += 1;
  Object.keys(a).forEach(x => { w += 1; if (!good.test(a[x])) bad.push([x, a[x]]); if (r.left.includes(+x) || (r.bad.includes(+x) && !(t.fix && t.fix[x]))) bad.push([x, '안 푼 것']); if (!r.bad.includes(+x) && r.lok == null) bad.push([x, '맞은 것']); }); }); });
ck('채점한 기록 ' + n + '개 · 막힌 곳 ' + w + '개 = 정한 이름뿐', [n > 5, w > 20, bad], [true, true, []]);
"""


def main(want):
    with Run() as R:
        c, p = R.page(390, 844, q='&omr=1&lis=1'); R.login(p)
        for n in want:
            try: r = p.evaluate('() => {' + PRE + T[n] + '\nreturn R; }')
            except Exception as e: OK[1] += 1; print('✕ ' + n + ' 멈춤', str(e)[:300]); continue
            for b, m, x, y in r: OK[not b] += 1; print(('○ ' if b else '✕ ') + n + ': ' + m, '' if b else '나온 것 %s · 바랄 것 %s' % (x, y))
        c.close()
    print('끝:', '맞음 %d · 틀림 %d' % tuple(OK)); return 1 if OK[1] else 0


if __name__ == '__main__':
    sys.exit(main([a for a in sys.argv[1:] if a in T] or list(T)))
