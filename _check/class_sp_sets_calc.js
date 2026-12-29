/* 세트 합치기 · 나누기 · 겹침만 빼기의 셈 검사(브라우저 없이 · 실행: node _check/class_sp_sets_calc.js) · 어휘와 이름은 모두 지어낸 것 */
var fs = require('fs'), path = require('path'), vm = require('vm'), R = path.join(__dirname, '..');
var w = { location: { search: '' }, navigator: {}, addEventListener: function () {}, localStorage: { getItem: function () { return null; }, setItem: function () {}, removeItem: function () {} } };
w.window = w; w.document = { addEventListener: function () {}, createElement: function () { return {}; } }; w.console = console; w.setTimeout = setTimeout; w.clearTimeout = clearTimeout;
vm.createContext(w);
['class-api.js', 'class-put.js', 'class-sets-t.js'].forEach(function (f) { vm.runInContext(fs.readFileSync(path.join(R, f), 'utf8'), w, { filename: f }); });
var L = w.Lec || w.LEC || w.HisLec, C, ok = 0, no = 0;
if (!L) { Object.keys(w).forEach(function (k) { if (w[k] && w[k].setNorm) L = w[k]; }); }
C = w.LecSetsT.calc(L);
function c(n, a, b) { var x = JSON.stringify(a), y = JSON.stringify(b); if (x === y) ok += 1; else { no += 1; console.log('  X', n, '\n     나옴', x, '\n     맞음', y); } }
function V(a, b) { return { n: '', w: a, m: b }; }
function many(p, n) { var o = [], i; for (i = 0; i < n; i += 1) o.push({ n: String(i + 1), w: p + i, m: p + '뜻' + i, k: 'k' + (i + 1) }); return o; }
/* 원장님이 보신 견본과 같은 겹침 짜임 */
var DUP = [['address', '주소'], ['present', '현재의'], ['object', '물건'], ['benefit', '이익'], ['require', '요구하다'], ['address', '다루다'], ['benefit', '이익'], ['issue', '문제, 쟁점'], ['present', '제시하다'], ['object', '반대하다'], ['issue', '문제, 쟁점'], ['require', '요구하다']].map(function (x) { return V(x[0], x[1]); });
var S1 = { id: '1', title: '고1 11월 모의 18~24번', kind: 'voc', on: '2026-12-20', cls: ['a'], items: many('aa', 38).concat(DUP.slice(0, 5)) },
  S2 = { id: '2', title: '고1 11월 모의 29~34번', kind: 'voc', on: '2026-12-21', cls: ['a'], items: many('bb', 35).concat(DUP.slice(5, 8)) },
  S3 = { id: '3', title: '고1 11월 모의 35~40번', kind: 'voc', on: '2026-12-22', cls: ['a', 'b'], items: many('cc', 41).concat(DUP.slice(8)) },
  S4 = { id: '4', title: '봄 교재 1~4강', kind: 'voc', on: '2026-12-01', cls: ['a'], items: many('dd', 240) },
  G5 = { id: '5', title: '11월 주요 구문', kind: 'gu', on: '2026-12-01', cls: ['a'], items: many('x', 24).map(function (q) { return { n: q.n, e: 'I saw ' + q.w + '.', t: q.m, p: '' }; }) },
  A = [S1, S2, S3], P, m;
function M(o) { var d = { mode: '', k: 0, dup: 1, all: 0, day: 1, first: '2026-12-29', name: '' }, k; for (k in o) d[k] = o[k]; return d; }
P = C.plan([S3, S1, S2], M(), 300);
c('합치기 처음', [P.mode, P.k, P.N, P.g.all, P.g.gone, P.name], ['j', 1, 120, 126, 6, '고1 11월 모의 18~40번']);
c('차례 = 번호', P.on.map(function (x) { return x.id; }), ['1', '2', '3']);
c('볼 반 = 모두', P.cls, ['a', 'b']);
c('두 뜻을 함께', P.g.items.filter(function (x) { return /^(address|object|issue|benefit)$/.test(x.w); }).map(function (x) { return x.w + ' ' + x.m; }), ['address 주소, 다루다', 'object 물건, 반대하다', 'benefit 이익', 'issue 문제, 쟁점']);
c('옛 열쇠는 안 베낌', P.jobs[0].items.some(function (x) { return 'k' in x; }), false);
c('원래 문항 그대로', S1.items[38].m, '주소');
P = C.plan(A, M({ dup: 0 }), 300); c('겹침 그대로', [P.N, P.g.gone], [126, 0]);
P = C.plan(A, M({ mode: 'x' }), 300);
c('겹침만 빼기', [P.x.n, P.k, P.x.sets.map(function (q) { return q.items.length; }), P.jobs.map(function (j) { return j.title; })], [3, 2, [43, 37, 43], ['고1 11월 모의 29~34번 (겹침 뺌)', '고1 11월 모의 35~40번 (겹침 뺌)']]);
c('겹침만: 공개일 · 반은 제 것', P.jobs.map(function (j) { return [j.on, j.cls, j.src.id]; }), [['2026-12-21', ['a'], '2'], ['2026-12-22', ['a', 'b'], '3']]);
c('뜻이 다른 어휘', P.x.other.map(function (d) { return d.w + ' ' + d.m; }), ['address 주소 / 다루다', 'present 현재의 / 제시하다', 'object 물건 / 반대하다']);
P = C.plan(A, M({ mode: 'x', all: 1 }), 300); c('뜻 달라도 빼기', [P.x.n, P.x.sets.map(function (q) { return q.items.length; })], [6, [43, 36, 41]]);
P = C.plan([S1, S2, S3, S4], M(), 300); c('300 넘음', [P.k, P.jobs.map(function (j) { return j.items.length; }), P.name, P.jobs[0].title], [2, [180, 180], '봄 교재 1~4강 외 3세트', '봄 교재 1~4강 외 3세트 1/2']);
P = C.plan([S4], M(), 300);
c('하나면 나누기', [P.mode, P.k, P.rec, P.opts, C.each(P.N, P.k, '개')], ['c', 8, 8, [4, 6, 8, 12], '30개씩']);
c('날마다', [P.jobs[0].on, P.jobs[7].on, P.jobs[0].title], ['2026-12-29', '2027-01-05', '봄 교재 1~4강 1일차']);
P = C.plan([S4], M({ day: 2 }), 300); c('주말 빼고', P.jobs.map(function (j) { return j.on.slice(5); }), ['12-29', '12-30', '12-31', '01-01', '01-04', '01-05', '01-06', '01-07']);
P = C.plan([S4], M({ day: 2, first: '2027-01-02' }), 300); c('첫날이 토요일', P.jobs[0].on, '2027-01-04');
P = C.plan([S4], M({ day: 0 }), 300); c('한 번에', [P.jobs[7].on, P.jobs[7].title], ['2026-12-29', '봄 교재 1~4강 8/8']);
P = C.plan([S4], M({ k: 9 }), 300); c('9세트', [C.each(P.N, P.k, '개'), P.jobs.map(function (j) { return j.items.length; })], ['26~27개씩', [27, 27, 27, 27, 27, 27, 26, 26, 26]]);
c('나눈 것을 이으면 그대로', [].concat.apply([], P.jobs.map(function (j) { return j.items; })).map(function (x) { return x.w; }), S4.items.map(function (x) { return x.w; }));
P = C.plan([G5], M(), 0); c('구문 나누기', [P.k, C.each(P.N, P.k, '문장')], [2, '12문장씩']);
P = C.plan([S1], M({ k: 99 }), 300); c('세트 수 끝', P.k, 8);
P = C.plan([{ id: '9', title: '한 개', kind: 'voc', cls: ['a'], items: many('z', 1) }], M(), 300); c('한 개는 못 나눔', P.k, 1);
P = C.plan([{ id: '9', title: '세 개', kind: 'voc', cls: ['a'], items: many('z', 3) }], M(), 300); c('세 개 = 두 세트', P.jobs.map(function (j) { return j.items.length; }), [2, 1]);
/* 한 세트 안의 겹침: 나누기는 그대로 두고, 겹침만 빼기도 앞 세트에 나온 것만 */
P = C.plan([{ id: '9', title: '되풀이', kind: 'voc', cls: ['a'], items: many('z', 20).concat(many('z', 20)) }], M(), 300); c('하나를 나눌 때는 빼지 않음', [P.N, P.g.gone], [40, 0]);
/* 대소문자 · 따옴표 · 빈칸 · 뜻의 품사와 괄호 */
var Q = [{ id: 'a', title: '가', kind: 'voc', on: '1', items: [V('Don’t', '하지 마'), V('look  into', '~을 조사하다'), V('fine', 'n. 벌금'), V('bank', '은행')] }, { id: 'b', title: '나', kind: 'voc', on: '2', items: [V("don't", '하지 마'), V('Look into', '조사하다(살피다)'), V('fine', 'a. 좋은, n. 벌금(과태료)'), V('Bank', '둑 (강가)')] }];
P = C.plan(Q, M(), 300); c('글이 같으면 겹침', [P.N, P.g.items.map(function (x) { return x.m; })], [4, ['하지 마', '~을 조사하다, 조사하다(살피다)', 'n. 벌금, a. 좋은', '은행, 둑 (강가)']]);
P = C.plan(Q, M({ mode: 'x' }), 300); c('겹침만 · 뜻 견줌', [P.x.n, P.jobs[0].items.map(function (x) { return x.w; })], [1, ['Look into', 'fine', 'Bank']]);
P = C.plan([Q[0], { id: 'c', title: '다', kind: 'voc', on: '3', items: Q[0].items.slice(0, 2) }], M({ mode: 'x' }), 300); c('모두 겹치면 만들 것이 없음', [P.k, P.x.none.length, P.x.n], [0, 1, 2]);
/* 뜻 200자 · 예문 */
var LG = new Array(199).join('가');
P = C.plan([{ id: 'a', title: 'a', kind: 'voc', items: [{ w: 'x', m: LG }, { w: 'bat', m: '박쥐' }, { w: 'cat', m: '고양이' }, { w: 'y', m: '와이', ex: 'A {y}.\n와이.' }] }, { id: 'b', title: 'b', kind: 'voc', items: [{ w: 'x', m: '나다라' }, { w: 'bat', m: '방망이', ex: 'A {bat}.' }, { w: 'cat', m: '고양이', zz: 'cat' }, { w: 'y', m: '와이', ex: 'B' }] }], M(), 300);
c('뜻 200자를 넘으면 따로 한 줄 · 예문 · 모르는 칸은 버림', P.g.items, [{ w: 'x', m: LG }, { w: 'bat', m: '박쥐, 방망이', ex: 'A {bat}.' }, { w: 'cat', m: '고양이' }, { w: 'y', m: '와이', ex: 'A {y}.\n와이.' }, { w: 'x', m: '나다라' }]);
c('따로 남은 것은 뺀 수에 안 듦', [P.g.all, P.g.gone, P.g.dup.map(function (x) { return x.w; })], [8, 3, ['bat', 'cat', 'y']]);
P = C.plan([{ id: 'a', title: 'a', kind: 'voc', items: [V('x', LG)] }, { id: 'b', title: 'b', kind: 'voc', items: [V('x', '나다라')] }, { id: 'c', title: 'c', kind: 'voc', items: [V('x', '마바사'), V('x', '나다라')] }], M(), 300);
c('셋째는 들어가는 줄에', P.g.items.map(function (x) { return x.m; }), [LG, '나다라, 마바사']);
P = C.plan([{ id: 'a', title: 'a', kind: 'voc', items: [V('x', '')] }, { id: 'b', title: 'b', kind: 'voc', items: [V('x', '엑스')] }], M(), 300); c('빈 뜻에 덧붙임', P.g.items[0].m, '엑스');
/* 뜻이 모두 앞에 있을 때만 같은 것 */
function X(a, b, o) { return C.plan([{ id: 'a', title: '가', kind: 'voc', on: '1', cls: ['a'], items: a.concat([V('p', '피')]) }, { id: 'b', title: '나', kind: 'voc', on: '2', cls: ['a'], items: b.concat([V('q', '큐')]) }], M({ mode: 'x', all: o || 0 }), 300); }
P = X([V('run', '달리다')], [V('run', '달리다, 운영하다')]); c('뜻이 더 있으면 남김', [P.x.n, P.x.other], [0, [{ w: 'run', m: '달리다 / 달리다, 운영하다' }]]);
P = X([V('run', '달리다')], [V('run', '달리다, 운영하다')], 1); c('뜻이 더 있어도 «빼기»면 뺌', P.x.n, 1);
P = X([V('run', '운영하다, 달리다')], [V('run', '달리다')]); c('뜻이 모두 앞에 있으면 뺌', [P.x.n, P.x.other.length], [1, 0]);
P = X([V('run', '달리다')], [V('run', '')]); c('뒤 뜻이 비면 같음', [P.x.n, P.x.other.length], [1, 0]);
P = X([V('run', '')], [V('run', '달리다')]); c('앞 뜻이 비면 뒤 뜻을 남김', [P.x.n, P.x.other], [0, [{ w: 'run', m: '달리다' }]]);
P = C.plan([{ id: 'a', title: '가', kind: 'voc', on: '1', items: [V('run', '달리다')] }, { id: 'b', title: '나', kind: 'voc', on: '2', items: [V('run', '운영하다')] }, { id: 'c', title: '다', kind: 'voc', on: '3', items: [V('run', '달리다, 운영하다'), V('z', '제')] }], M({ mode: 'x' }), 300); c('뜻이 앞 두 세트에 나뉘어 있어도 뺌', P.x.sets.map(function (q) { return q.items.length; }), [1, 1, 1]);
/* 차례: 번호 없음 · 같은 공개일 → 먼저 만든 것 */
function O(a) { return C.order(a.map(function (q, i) { return { id: i, title: q[0], on: q[1], at: q[2] }; })).map(function (x) { return x.title; }); }
c('같은 날 = 만든 때', O([['나중', '2026-12-29', '2026-12-29T03:00:00+00:00'], ['먼저', '2026-12-29', '2026-12-29T11:00:00+09:00']]), ['먼저', '나중']);
c('공개일이 만든 때보다 앞', O([['가', '2026-12-30', '2026-12-01T00:00:00Z'], ['나', '2026-12-29', '2026-12-02T00:00:00Z']]), ['나', '가']);
c('만든 때를 모르면 목록 차례', O([['가', '2026-12-29', '2026-12-29T03:00:00Z'], ['나', '2026-12-29']]), ['가', '나']);
c('번호가 있으면 번호', O([['2과', '2026-12-29', '2026-12-01T00:00:00Z'], ['1과', '2026-12-29', '2026-12-02T00:00:00Z']]), ['1과', '2과']);
/* 볼 반이 지워진 세트의 겹침만 빼기 */
var NC = [{ id: 'a', title: '가', kind: 'voc', on: '1', cls: ['a'], items: [V('x', '엑스')] }, { id: 'b', title: '나', kind: 'voc', on: '2', cls: [], items: [V('x', '엑스'), V('y', '와이')] }, { id: 'c', title: '다', kind: 'voc', on: '3', cls: ['c'], items: [V('x', '엑스'), V('z', '제')] }];
P = C.plan(NC, M({ mode: 'x' }), 300); c('반이 없으면 고르게', [P.need.length, P.cls, P.jobs.map(function (j) { return j.cls; })], [1, [], [[], ['c']]]);
P = C.plan(NC, M({ mode: 'x', cls: ['b'] }), 300); c('고른 반은 그 세트에만', P.jobs.map(function (j) { return j.cls; }), [['b'], ['c']]);
/* 번호 다시 매기기 */
function RN(a) { return C.plan(a.map(function (q, i) { return { id: String(i), title: 't' + i + 'x', kind: 'voc', on: String(i), cls: ['a'], items: q.map(function (n, j) { return { n: n, w: 'w' + i + '-' + j, m: '뜻' }; }) }; }), M(), 300).g.items.map(function (x) { return x.n; }); }
c('1, 2, 1, 2 → 1부터', RN([['1', '2'], ['1', '2']]), ['1', '2', '3', '4']); c('되풀이 없으면 그대로', RN([['18', '19'], ['29', '30']]), ['18', '19', '29', '30']);
c('빈 번호는 그대로', RN([['', ''], ['', '']]), ['', '', '', '']); c('지문 번호는 그대로', RN([['18', '18', '19'], ['19', '20']]), ['18', '18', '19', '19', '20']);
P = C.plan([S1, S2], M(), 300); c('겹침을 뺀 뒤 1부터 끝까지', [P.g.items[0].n, P.g.items[P.N - 1].n, S1.items[38].n], ['1', String(P.N), '']);
/* 이름 */
function N() { return C.autoName([].slice.call(arguments).map(function (t) { return { title: t }; })); }
c('이름 1', N('3강 어휘', '4강 어휘'), '3~4강 어휘'); c('이름 2', N('고1 3월 모의 어휘', '고1 6월 모의 어휘'), '고1 3·6월 모의 어휘');
c('이름 3', N('어휘 1/2', '어휘 2/2'), '어휘'); c('이름 4', N('어휘 1~300', '어휘 301~600'), '어휘 1~600'); c('이름 5', N('가나 어휘', '다라 어휘', '마바'), '가나 어휘 외 2세트');
c('이름 6', N('모의 18번', '모의 1번'), '모의 1·18번'); c('이름 7', N('복습 9일차', '복습 10일차'), '복습 9~10일차'); c('이름 8', N('같은 이름', '같은 이름'), '같은 이름 외 1세트');
c('이름 60자', C.plan([{ id: '1', title: new Array(61).join('가'), kind: 'voc', cls: [], items: many('q', 60) }], M(), 300).jobs[0].title.length, 60);
/* 문법: 50문제 */
P = C.plan([1, 2, 3].map(function (i) { return { id: 's' + i, title: '문법 ' + i + '과', kind: 'gram', cls: ['a'], items: many('g' + i, 30).map(function (q) { return { n: q.n, s: q.w + ' (is / are)', a: 'is', x: '', p: '' }; }) }; }), M(), 50);
c('문법 50 넘음', [P.k, P.jobs.map(function (j) { return j.items.length; }), P.name], [2, [45, 45], '문법 1~3과']);
P = C.plan([S4], M({ names: { 2: '따로 적은 이름' } }), 300); c('하나만 고친 이름', [P.jobs[1].title, P.jobs[2].title], ['봄 교재 1~4강 2일차', '따로 적은 이름']);
console.log('셈 맞음', ok, '틀림', no); process.exit(no ? 1 : 0);
