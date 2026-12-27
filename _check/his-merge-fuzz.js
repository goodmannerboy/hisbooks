/* 세 갈래 합치기 무작위 견줌 (his-merge-fuzz) — index.html 의 _hisTake3. 칸 133개마다 «누가 고쳤나»를 알고 있으므로 기대값을 따로 셈해 견준다(§8-318)
     node _check/his-merge-fuzz.js <index.html> <앞 판 index.html> [몇 번 = 1500]     # 15초 안팎
   앞 판은 «합치기 규칙(mergeAppData) 자체는 글자까지 그대로인가»를 보는 데만 쓴다. 자료는 모두 지어낸 것 */
'use strict';
const NEW = process.argv[2], OLD = process.argv[3] || NEW, N = Number(process.argv[4] || 1500), H = require('./arc_node.js');
const cl = (x) => JSON.parse(JSON.stringify(x));
let seed = 20261228; const rnd = () => { seed = (seed + 0x6D2B79F5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
const R = (n) => Math.floor(rnd() * n), pick = (a) => a[R(a.length)];
const sortKeys = (x) => { if (Array.isArray(x)) return x.map(sortKeys); if (x && typeof x === 'object') { const o = {}; Object.keys(x).sort().forEach((k) => { if (x[k] !== undefined) o[k] = sortKeys(x[k]); }); return o; } return x; };
const S = (x) => JSON.stringify(sortKeys(x));

function tab(file) { const ck = new H.Clock(Date.parse('2026-12-28T03:00:00Z')); return H.openTab({ code: H.extract(file, false), disk: new H.Disk(5e6), clock: ck, cloud: new H.Cloud(ck), dev: 'A', app: false }); }
function base() {
  const d = { classes: [], teacher: '원장', cashOpening: 1000, records: [], counsels: [], cash: [], leftStudents: [], testNames: {}, scholarshipPayments: {}, monthlyComments: {}, mcT: {}, profileComments: {}, pcT: {}, teacherCalendar: {}, payStaff: [], payroll: {}, exams: [], examSets: [] };
  for (let c = 0; c < 3; c++) { const cc = { id: 'C' + c, name: '반' + c, owner: '쌤' + c, schedule: { days: ['월'], start: '18:00' }, students: [], makeups: [] };
    if (c === 1) { cc.schedT = 5; cc.nameT = 5; }
    for (let i = 0; i < 3; i++) { const s = { id: 's' + c + i, name: '학생' + c + i, school: '가고', grade: '고1', startMileage: 10, withdrawn: false, registeredAt: '2026.03.02', enrollDate: '2026.03.02', pending: false, enrollConfirmed: true, intake: { a: '1', b: '2' }, levelTest: { sc: 70 }, fees: { '2026-11': { status: '미납', amount: 1 }, '2026-12': { status: '미납', amount: 1, t: 3 } } };
      if (i === 1) { s.wdT = 4; s.schT = 4; s.intakeT = 4; s.enrT = 4; } cc.students.push(s); }
    for (let i = 0; i < 2; i++) cc.makeups.push({ id: 'm' + c + i, date: '2026.12.0' + (i + 1), note: '보강' });
    d.classes.push(cc); }
  for (let i = 0; i < 6; i++) { d.records.push({ id: 'r' + i, classId: 'C' + (i % 3), studentId: 's' + (i % 3) + '0', date: '2026.12.1' + i, lesson: '수업', editT: i % 2 ? 5 : undefined, mileageConfirmed: false }); d.counsels.push({ id: 'k' + i, note: '상담' }); d.cash.push({ id: 'h' + i, amt: 100, memo: '현금' }); d.leftStudents.push({ id: 'L' + i, name: '퇴원' + i, memo: '메모' }); d.testNames['a' + i] = '시험'; d.scholarshipPayments['p' + i] = [{ amt: 1, d: '1' }]; d.monthlyComments['s' + i + '|2026-12'] = '월간'; d.profileComments['s' + i] = '프로필'; if (i % 2) { d.mcT['s' + i + '|2026-12'] = 5; d.pcT['s' + i] = 5; } d.payStaff.push({ name: '직원' + i, pay: 1, t: i % 2 ? 5 : 0 }); d.payroll['q' + i] = { v: 1, t: i % 2 ? 5 : 0 }; }
  d.teacherCalendar = { 가: [{ id: 'e0', t: '일정' }, { id: 'e1', t: '일정' }], 나: [{ id: 'e2', t: '일정' }] };
  return cl(d);
}
/* 칸 목록: [이름, 읽기, 쓰기(값), 묶음(같이 움직이는 칸)] — 도장 없이 고치는 자리 */
const st = (d, c, i) => d.classes[c].students[i];
function cells() {
  const L = []; const add = (n, g, s) => L.push({ n, g, s });
  add('teacher', (d) => d.teacher, (d, v) => { d.teacher = v; }); add('cashOpening', (d) => d.cashOpening, (d, v) => { d.cashOpening = v; });
  for (let c = 0; c < 3; c++) { add('owner' + c, (d) => d.classes[c].owner, (d, v) => { d.classes[c].owner = v; }); add('sched' + c, (d) => S(d.classes[c].schedule), (d, v) => { d.classes[c].schedule = { days: ['화'], start: String(v) }; });
    if (c !== 1) add('cname' + c, (d) => d.classes[c].name, (d, v) => { d.classes[c].name = v; });
    for (let i = 0; i < 2; i++) add('mk' + c + i, (d) => S(d.classes[c].makeups.find((x) => x.id === 'm' + c + i)), (d, v) => { Object.assign(d.classes[c].makeups.find((x) => x.id === 'm' + c + i), { note: String(v), by: v }); });
    for (let i = 0; i < 3; i++) { add('sm' + c + i, (d) => st(d, c, i).startMileage, (d, v) => { st(d, c, i).startMileage = v; }); if (i !== 1) add('sch' + c + i, (d) => st(d, c, i).school, (d, v) => { st(d, c, i).school = v; });
      add('wd' + c + i, (d) => S([st(d, c, i).withdrawn, st(d, c, i).withdrawnAt || 0, st(d, c, i).withdrawReason || 0]), (d, v) => { Object.assign(st(d, c, i), { withdrawn: true, withdrawnAt: String(v), withdrawReason: 'r' + v }); });
      add('in' + c + i, (d) => st(d, c, i).intake.a, (d, v) => { st(d, c, i).intake.a = String(v); }); add('lt' + c + i, (d) => S(st(d, c, i).levelTest), (d, v) => { st(d, c, i).levelTest = { sc: v }; });
      add('rg' + c + i, (d) => S([st(d, c, i).registeredAt, st(d, c, i).startPlan || 0]), (d, v) => { Object.assign(st(d, c, i), { registeredAt: String(v), startPlan: 'p' + v }); });
      add('fee' + c + i, (d) => S(st(d, c, i).fees['2026-11']), (d, v) => { st(d, c, i).fees['2026-11'] = { status: '완납', amount: v, paid: true }; }); } }
  for (let i = 0; i < 6; i++) { const by = (k, id) => (d) => d[k].find((x) => x.id === id);
    add('rec' + i, (d) => by('records', 'r' + i)(d).lesson, (d, v) => { by('records', 'r' + i)(d).lesson = String(v); }); add('co' + i, (d) => by('counsels', 'k' + i)(d).note, (d, v) => { by('counsels', 'k' + i)(d).note = String(v); });
    add('ca' + i, (d) => S(by('cash', 'h' + i)(d)), (d, v) => { Object.assign(by('cash', 'h' + i)(d), { amt: v, memo: 'm' + v }); }); add('ls' + i, (d) => by('leftStudents', 'L' + i)(d).memo, (d, v) => { by('leftStudents', 'L' + i)(d).memo = String(v); });
    add('tn' + i, (d) => d.testNames['a' + i], (d, v) => { d.testNames['a' + i] = String(v); }); add('mc' + i, (d) => d.monthlyComments['s' + i + '|2026-12'], (d, v) => { d.monthlyComments['s' + i + '|2026-12'] = String(v); });
    add('pc' + i, (d) => d.profileComments['s' + i], (d, v) => { d.profileComments['s' + i] = String(v); }); add('ps' + i, (d) => d.payStaff.find((x) => x.name === '직원' + i).pay, (d, v) => { d.payStaff.find((x) => x.name === '직원' + i).pay = v; }); add('pr' + i, (d) => d.payroll['q' + i].v, (d, v) => { d.payroll['q' + i].v = v; }); }
  ['가:e0', '가:e1', '나:e2'].forEach((q) => { const [u, id] = q.split(':'); add('ev' + id, (d) => d.teacherCalendar[u].find((x) => x.id === id).t, (d, v) => { d.teacherCalendar[u].find((x) => x.id === id).t = String(v); }); });
  return L;
}
(function main() {
  const T = tab(NEW), O = tab(OLD), CE = cells(); let bad = 0, n = 0; const fail = (m) => { if (bad++ < 12) console.log('  ✗ ' + m); };
  const call = (t, f, ...a) => { a.forEach((x, i) => { t.ctx['__a' + i] = x; }); return t.ev(f); };
  const merge = (t, a, b) => { t.ctx.__a0 = a; t.ctx.__a1 = b; return t.ev('window.__hisMergeAppData(__a0, __a1)'); };
  const t3 = (nw, my, bs, cw) => { T.ctx.__a0 = nw; T.ctx.__a1 = my; T.ctx.__a2 = bs; T.ctx.__a3 = cw; return T.ev('window.__hisTake3(__a0, __a1, __a2, __a3)'); };
  for (let k = 0; k < N; k++) {
    const bs = base(), nw = cl(bs), my = cl(bs), who = {}; const pN = pick([0, 0.05, 0.3, 0.7]), pM = pick([0, 0.05, 0.3]);
    CE.forEach((c, i) => { const a = rnd() < pN, b = rnd() < pM; if (a) c.s(nw, 1000 + i); if (b) c.s(my, 5000 + i); who[c.n] = (a ? 1 : 0) + (b ? 2 : 0); });
    // 한쪽에만 있는 것
    const addN = rnd() < 0.5, addM = rnd() < 0.5; if (addN) { nw.counsels.push({ id: 'kN', note: '클라우드 새 상담' }); nw.classes[0].makeups.push({ id: 'mN', note: '새 보강' }); nw.classes[2].students.push({ id: 'sN', name: '새학생N' }); }
    if (addM) { my.counsels.push({ id: 'kM', note: '이 기기 새 상담' }); my.classes[0].makeups.push({ id: 'mM', note: '새 보강' }); my.classes[2].students.push({ id: 'sM', name: '새학생M' }); my.cash.push({ id: 'hM', amt: 7 }); }
    const cw = rnd() < 0.5 ? 1 : 0, s0 = [S(nw), S(my), S(bs)], full = merge(T, nw, t3(nw, my, bs, cw)); n++;
    if (S(nw) !== s0[0] || S(my) !== s0[1] || S(bs) !== s0[2]) { fail('넣은 값이 고쳐짐 #' + k); break; }
    CE.forEach((c) => { let g; try { g = c.g(full); } catch (e) { fail(c.n + ' 없어짐 #' + k); return; } const w = who[c.n], want = (w === 1 || (w === 3 && cw)) ? c.g(nw) : (w === 0) ? c.g(bs) : c.g(my); if (g !== want) fail('#' + k + ' ' + c.n + ' 고친 쪽 ' + w + ' : 나온 값 ' + g + ' · 기대 ' + want); });
    const has = (L, id) => L.some((x) => x.id === id);
    if (addN && !(has(full.counsels, 'kN') && has(full.classes[0].makeups, 'mN') && has(full.classes[2].students, 'sN'))) fail('클라우드에만 있던 것이 사라짐 #' + k);
    if (addM && !(has(full.counsels, 'kM') && has(full.classes[0].makeups, 'mM') && has(full.classes[2].students, 'sM') && has(full.cash, 'hM'))) fail('이 기기에만 있던 것이 사라짐 #' + k);
    // 바탕을 모르면 예전과 글자까지 같다 · 받은 것이 바탕 그대로면 예전과 같다
    if (t3(nw, my, null) !== my) fail('바탕 없음인데 다른 값'); if (JSON.stringify(merge(T, nw, my)) !== JSON.stringify(merge(O, nw, my))) fail('합치기 규칙 자체가 달라짐 #' + k);
    if (t3(bs, my, bs, cw) !== my) fail('받은 것이 바탕 그대로인데 손댐 #' + k); if (t3(nw, nw, bs) !== nw) fail('같은 것인데 손댐');
    // 도장이 있는 칸은 예전과 같다: 이 기기가 나중에 고친 것 · 클라우드가 나중에 고친 것
    const n2 = cl(nw), m2 = cl(my); n2.classes[0].schedule = { days: ['N'] }; n2.classes[0].schedT = 100 + R(3); m2.classes[0].schedule = { days: ['M'] }; m2.classes[0].schedT = 100 + R(3); n2.records[0].editT = 200 + R(3); n2.records[0].lesson = 'N'; m2.records[0].editT = 200 + R(3); m2.records[0].lesson = 'M'; n2.mcT['s0|2026-12'] = 50 + R(3); n2.monthlyComments['s0|2026-12'] = 'N'; m2.mcT['s0|2026-12'] = 50 + R(3); m2.monthlyComments['s0|2026-12'] = 'M';
    const a = merge(T, n2, t3(n2, m2, bs)), o = merge(O, n2, m2); const f = (x) => S([x.classes[0].schedule, x.classes[0].schedT, x.records[0], x.monthlyComments['s0|2026-12'], x.mcT]); if (f(a) !== f(o)) fail('도장 있는 칸이 예전과 다름 #' + k);
  }
  // 학생을 다른 반으로 옮긴 경우 · 이름이 다른 같은 번호 · 되살리기(restoreT) · 이상한 모양
  { const bs = base(), nw = cl(bs), my = cl(bs); const s = nw.classes[0].students.shift(); s.startMileage = 77; nw.classes[2].students.push(s); nw.stuClass = { s00: { cid: 'C2', t: 9, nm: '학생00' } };
    const o = merge(T, nw, t3(nw, my, bs)); const at = o.classes.filter((c) => c.students.some((x) => x.id === 's00')); if (at.length !== 1 || at[0].id !== 'C2' || at[0].students.find((x) => x.id === 's00').startMileage !== 77) fail('반을 옮긴 학생: ' + JSON.stringify(at.map((c) => [c.id, c.students.find((x) => x.id === 's00').startMileage]))); n++; }
  { const bs = base(), nw = cl(bs), my = cl(bs); nw.classes[0].students[0].name = '다른이름'; const o1 = merge(T, nw, t3(nw, my, bs)), o2 = merge(O, nw, my); if (S(o1) !== S(o2)) fail('이름이 다른 같은 번호: 예전과 다름'); n++; }
  { const bs = base(), nw = cl(bs), my = cl(bs); nw.classes[0].students[0].name = '학 생00'; nw.classes[0].students[0].startMileage = 5; const o1 = merge(T, nw, t3(nw, my, bs)); if (o1.classes[0].students[0].name !== '학 생00' || o1.classes[0].students[0].startMileage !== 5) fail('띄어쓰기만 다른 이름: ' + o1.classes[0].students[0].name); n++; }
  { const bs = base(), nw = cl(bs), my = cl(bs); nw.restoreT = 9; nw.teacher = '복원'; if (t3(nw, my, bs) !== my) fail('되살리기 시각이 다르면 그대로'); if (merge(T, nw, my).teacher !== '복원') fail('되살리기'); my.restoreT = 9; if (merge(T, nw, t3(nw, my, bs)).teacher !== '복원') fail('되살리기 뒤 같은 시각'); n++; }
  { const odd = [null, undefined, 1, 'x', [], {}, { classes: null }, { classes: [null, { id: 'C0' }, { id: 'C0', students: null, makeups: [null] }] }, { records: [null, {}], cash: [null, { id: null }], counsels: {}, payStaff: ['가', null, { }], testNames: [], teacherCalendar: { 가: null, 나: {} }, monthlyComments: null, payroll: { a: null } }]; let c = 0;
    for (const a of odd) for (const b of odd) for (const d of odd) { try { const r = t3(a, b, d); if (r === undefined && b !== undefined) fail('이상한 모양에서 값이 사라짐'); c++; } catch (e) { fail('이상한 모양에서 오류 ' + e.message); } } n += c; }
  // 빠르기 — 진짜만 한 크기(일지 2,200개 · 학생 90명)
  { const bs = base(); for (let i = 0; i < 2200; i++) bs.records.push({ id: 'z' + i, classId: 'C' + i % 3, studentId: 's' + i % 3 + i % 3, date: 'd' + i, lesson: '가'.repeat(700), editT: i, scores: [1, 2, 3, 4], ob: { a: 1, b: '나'.repeat(60) } }); for (let i = 0; i < 90; i++) bs.classes[i % 3].students.push(Object.assign(cl(bs.classes[0].students[0]), { id: 'w' + i, name: '학' + i }));
    const nw = cl(bs), my = cl(bs); nw.classes[0].owner = '새'; nw.records[5].lesson = 'x'; const t0 = process.hrtime.bigint(); let r; for (let i = 0; i < 10; i++) r = t3(nw, my, bs); const ms = Number(process.hrtime.bigint() - t0) / 1e7; const t1 = process.hrtime.bigint(); for (let i = 0; i < 3; i++) merge(T, nw, my); const mm = Number(process.hrtime.bigint() - t1) / 3e6; console.log('  빠르기: 세 갈래 ' + ms.toFixed(1) + 'ms · 합치기 ' + mm.toFixed(1) + 'ms · 글 ' + JSON.stringify(bs).length + '자'); if (r.classes[0].owner !== '새' || r === my) fail('큰 자료에서 못 고침'); }
  console.log((bad ? '✗ 틀림 ' + bad : '모두 맞음') + ' · 견줌 ' + n + '번 × 칸 ' + CE.length); process.exit(bad ? 1 : 0);
})();
