# -*- coding: utf-8 -*-
"""히즈클래스 선생님 «학생으로 보기 · 해 보기»(12-29) 화면 시험
python _check/class_see_try_e2e.py          (전부) · python _check/class_see_try_e2e.py 약속 어휘   (이름이 든 것만 · 한 가지씩은 1분 안)
- 이름: 약속 · 어휘 · 다시 · 문법 · 외우기 · 시간 · 두번 · 듣기 · 녹음 · 말하기 · 글 · 과제 · 막기 · 차례 · 쓰는중 · 폭 · 연습
- 진짜 서버는 부르지 않음: 가짜 supabase 의 lec_see_try 답 = 연습 서버 LecMock.seeTry. 서버로 나간 물음을 하나하나 적어 lec_see_try(허락 함수) · 파일 주소 받기 말고는 하나도 없어야 맞고,
  한 가지를 할 때마다 연습 서버 저장본(그 학생 자료 전부)이 한 글자도 안 바뀌어야 맞음
- 옛 서버(함수 없음 = «보기만» 그대로)는 class_see_e2e.py
- HIS_SEE_SHOTS=폴더 면 그림을 남김(연습 학생만) · 컴퓨터가 붐비면 HIS_SEE_MS=25000
"""
import json, os, re, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import class_see_e2e as B
from class_see_e2e import Run, Real, ck, inner, band, body, toast, keys, tok, SU, CORS, READ
from class_rx_stu import SAY, wav
SHOT = B.SHOT; bad = B.bad
DO = set('lec_set_card lec_set_test lec_set_ans lec_set_due lec_lis_save lec_rec_begin lec_rx_begin lec_rec_done lec_mark_set lec_hk_tap lec_ask lec_qdel lec_voice_put lec_voice_me lec_voice_del lec_cheer_put lec_omr_save lec_omr_chk_save'.split())
Q = '&lis=1&jn=1&hk=1&goal=1&vo=1'; S = 's1002|이바다'; SUB = '무엇이든 해 보세요 · 이 학생 기록에 남지 않아요'; BLK = '이 단추는 학생 휴대폰에서만 돼요.'

# 연습 서버 LecMock.seeTry 가 약속대로인지(저장본을 부를 때마다 견줌) = 선생님 화면 창 안에서 한 번에
PACT = r"""
(() => {
  const M = window.LecMock, out = [], S = 's1002|이바다', DB = 'lec-demo-v1', raw = () => localStorage.getItem(DB), D = () => JSON.parse(raw()), J = JSON.stringify;
  const ck = (n, ok, m) => out.push([n, !!ok, m === undefined ? '' : (typeof m === 'string' ? m : J(m) || '').slice(0, 260)]);
  const me = w => M.staff.setMe(w ? { email: w + '@his.kr' } : null), put = f => { const d = D(); f(d); localStorage.setItem(DB, J(d)); };
  const row = (id, sid, set, kind, day) => ({ id: '00000000-0000-4000-8000-0000000000' + id, sid, set_id: set, kind, day, n: 1, qs: [{ k: 'zz', f: 'w', p: '', o: null, a: 'x', x: '', pt: '' }], ans: [{ v: 'x', r: true, at: new Date().toISOString() }], got: 1, sc: 1, created_at: new Date().toISOString(), done_at: new Date().toISOString(), drawn: false });
  let st = null, last = null, moved = 0;
  const T = (fn, a, s) => { const b = raw(), v = M.seeTry(S, fn, a || {}, s === undefined ? st : s); if (raw() !== b) { moved += 1; out.push([fn + ' 뒤에 저장본이 달라짐', false, '']); } if (v.ok && s === undefined) st = v.st; last = v; return v.ok ? v.r : v; };
  const home = () => T('lec_set_home').sets, by = k => home().filter(x => x.kind === k)[0], reset = () => { st = null; };
  /* 정답은 상태 속 시험판에만 있음(학생 답에는 없음) */
  const play = (r, wrong) => { let e = r, i; const t = () => st.try.filter(x => x.id === r.try)[0], q = t().qs; for (i = 0; i < q.length; i += 1) if (!t().ans[i]) { e = T('lec_set_ans', { p_try: r.try, p_i: i, p_v: i < (wrong || 0) ? 'zzz' : q[i].a }); if (!e.ok) return e; } return e; };
  const uq = r => { const o = {}; st.try.filter(x => x.id === r.try)[0].qs.forEach(q => { o[q.k] = 1; }); return Object.keys(o).length; };
  /* ---- 들어오는 문 */
  me(null); ck('로그인 없음 = forbidden', T('lec_home', {}, null).err === 'forbidden', last);
  me('joey'); ck('남의 반 학생 = forbidden', M.seeTry('s2001|한겨울', 'lec_home', {}, null).err === 'forbidden');
  me('benjamin'); ck('없는 학생 = nomatch', M.seeTry('s9|없는이', 'lec_home', {}, null).err === 'nomatch');
  ck('목록 밖 함수 = fn', ['lec_consent', 'lec_login', 'lec_logout', 'lec_beat2', 'lec_feed_seen', 'lec_set_test_v2', 'lec_push_save', 'constructor'].every(f => M.seeTry(S, f, {}, null).err === 'fn'));
  /* ---- 읽기 스무 가지 = 지금의 «보기만»과 같은 답 */
  {
    const lec = D().lecture[0].id, sets = home(), v = sets.filter(x => x.kind === 'voc')[0].id, li = T('lec_more').lis[0].id, dc = T('lec_more').doc[0].id;
    const A = { lec_paper: {}, lec_qna_peek: { p_lecture: lec }, lec_qna_list: { p_lecture: lec }, lec_family: { p_who: 's' }, lec_lis_open: { p_id: li }, lec_doc_open: { p_id: dc }, lec_set_items: { p_set: v }, lec_set_more: { p_from: 0 }, lec_views_me: { p_lecture: lec }, lec_set_open_v2: { p_set: v, p_md: 'x' } }, no = [];
    'lec_home lec_att lec_mark_me lec_views_me lec_hk_me lec_paper lec_pdf lec_qna_peek lec_qna_list lec_family lec_range_me lec_feed_me lec_more lec_lis_open lec_doc_open lec_set_home lec_set_home_v2 lec_set_items lec_set_more lec_set_open_v2'.split(' ').forEach(f => {
      const run = g => { try { return J(g()).replace(/"now":"[^"]*"/g, '').replace(/"ts":\d+/, '').replace(/"(at|last|exp_at)":"[^"]*"/g, ''); } catch (e) { return '✕' + e.status + e.message; } };
      const a = run(() => M.see(S, f, A[f] || {}).r), b = run(() => M.seeTry(S, f, A[f] || {}, null).r); if (a !== b) { let i = 0; while (a[i] === b[i]) i += 1; no.push([f, a.slice(i - 60, i + 60), b.slice(i - 60, i + 60)]); };
    });
    ck('읽기 스무 가지 = 같은 답', !no.length, no);
    ck('읽기만 했을 때 상태는 비어 있음', T('lec_set_home', {}, null).ok && J(last.st) === '{}', last.st);
  }
  /* ---- 듣기 해설(x) = 선생님에게는 채점 전에도 · 해 보기 없는 서버(notry)는 지금 규칙 그대로 */
  { const d = D(), L0 = d.li.lis.filter(x => T('lec_more').lis.some(y => y.id === x.id) && !(d.li.tr[x.id + '|' + S] || {}).graded_at)[0], A0 = L0 && d.li.aud.filter(x => x.id === L0.aud)[0], i = A0 ? A0.x.findIndex(x => x) : -1, P0 = L0 && L0.aud + '/x' + String(i + 1).padStart(2, '0') + '.m4a';
    window.__lecNoTry = 1; const off = L0 && M.seeUrls(S, 'lec-aud', [P0]); window.__lecNoTry = 0; const on = L0 && M.seeUrls(S, 'lec-aud', [P0]); ck('듣기 해설 = 채점 전에도 열림 · 옛 서버는 그대로 닫힘', L0 && on && on[P0] && !(off && off[P0]), [P0, !!on, off]); }
  /* ---- 어휘 */
  let v = by('voc'), r, e, n; const real = J(v.me);
  r = T('lec_set_test', { p_set: v.id }); n = uq(r); ck('어휘: 아직 통과 전이면 실제처럼 틀린 것 + 그만큼의 아는 것(' + n + '개)', r.ok && n === 2 * (v.n - v.me.kn), [n, v.me]);
  ck('어휘: 답에 정답이 없음 · 상태 줄에 sid 없음', !/"a":"/.test(J(r.qs || r)) && !/"sid"/.test(J(st)), J(r).slice(0, 200));
  e = play(r); ck('어휘: 다 맞히면 통과', e.end && e.end.pass === true && e.end.kn === v.n, e.end); ck('어휘: 이 창의 목록도 통과 · 남은 횟수는 늘 5', by('voc').me.test === 'pass' && by('voc').me.left === 5, by('voc').me);
  r = T('lec_set_test', { p_set: v.id }); ck('통과한 세트 = 처음부터 전체 문항', r.ok && st.try.filter(x => x.id === r.try)[0].qs.length === v.n, r); e = play(r, 10); ck('어휘: 많이 틀리면 미통과', e.end && e.end.pass === false && e.end.kn === v.n - 10, e.end);
  r = T('lec_set_test', { p_set: v.id }); ck('미통과 뒤 다시 = 실제 규칙 그대로 20개', r.ok && uq(r) === 20, r.err || uq(r)); T('lec_set_ans', { p_try: r.try, p_i: 0, p_v: 'zzz' }); e = T('lec_set_test', { p_set: v.id }); ck('풀다가 다시 들어오면 이어서', e.try === r.try, e);
  ck('실제 기록은 그대로', J(T('lec_set_home', {}, null).sets.filter(x => x.kind === 'voc')[0].me) === real);
  reset(); ck('상태를 비우면 처음 그대로', J(by('voc').me) === real);
  /* 오늘 다섯 번 다 쓴 세트 · 진짜로 통과한 세트 */
  const b0 = raw(), key = M.rpc('lec_login', { p_name: '이바다', p_pin: '2345', p_dev: 't' }).key, today = new Date(Date.now() + 9 * 3600e3).toISOString().slice(0, 10);
  put(d => { for (let i = 0; i < 5; i += 1) d.stry.push(row('0' + i, S, v.id, 'test', today)); });
  ck('다섯 번 다 쓴 세트: 학생에게는 limit', M.rpc('lec_set_test', { p_key: key, p_set: v.id }).err === 'limit'); ck('다섯 번 다 쓴 세트: 해 보기 목록은 남은 횟수 5 · 보기만은 0', by('voc').me.left === 5 && M.see(S, 'lec_set_home', {}).r.sets.filter(x => x.id === v.id)[0].me.left === 0, by('voc').me); T('lec_set_card', { p_set: v.id, p_marks: { [T('lec_set_items', { p_set: v.id }).items[0].k]: 1 } }); ck('다섯 번 다 쓴 세트: 외우기 뒤에도 남은 횟수 5', last.ok && by('voc').me.left === 5, last.r); reset(); r = T('lec_set_test', { p_set: v.id }); ck('다섯 번 다 쓴 세트: 해 보기는 시험이 열림', r.ok, r); e = play(r, 40); ck('다 쓴 뒤에도 또 볼 수 있음', e.end.next === 'retake', e.end);
  ck('하루 물린 날이 상태에 안 섞임', !st.try.some(x => /^00000000/.test(x.id)) && st.try.every(x => x.day === today), st.try.map(x => [x.id, x.day]));
  reset(); put(d => { const p = d.sprog.filter(x => x.sid === S && x.set_id === v.id)[0]; p.pass_at = new Date().toISOString(); p.kn = Object.keys(p.cards); });
  ck('진짜로 통과한 세트: 학생에게는 pass', M.rpc('lec_set_test', { p_key: key, p_set: v.id }).err === 'pass'); r = T('lec_set_test', { p_set: v.id }); ck('진짜로 통과한 세트: 해 보기는 전체 문항', r.ok && st.try[0].qs.length === v.n && st.prog[0].pass_at === null && st.prog[0].tn === 1 && st.prog[0].best === 0, r);
  localStorage.setItem(DB, b0); reset();
  /* ---- 문법 · 쌓인 오답 */
  let g = by('gram'); r = T('lec_set_test', { p_set: g.id }); e = play(r, 5); ck('문법: 풀고 미통과', e.end && !e.end.pass && e.end.sc === e.end.n - 5, e.end || e); ck('문법: 끝난 답의 next 는 실제 그대로 tomorrow · 목록은 now', e.end.next === 'tomorrow' && by('gram').me.next === 'now', [e.end.next, by('gram').me]); r = T('lec_set_test', { p_set: g.id }); ck('문법: 오늘 바로 또 볼 수 있음', r.ok, r); e = play(r); ck('문법: 통과', e.end && e.end.pass, e.end);
  reset(); r = T('lec_set_due'); ck('쌓인 오답: 열림', r.ok && r.try, r); e = play(r); ck('쌓인 오답: 끝까지 · 통과 셈 없음', e.end && e.end.sc === e.end.n && e.end.pass === false, e.end); ck('쌓인 오답: 여러 세트의 카드가 상태에', st.prog.length >= 1 && T('lec_set_home').due !== undefined, st.prog.length);
  put(d => { for (let i = 0; i < 10; i += 1) d.stry.push(row('' + (10 + i), S, null, 'due', today)); });
  reset(); r = T('lec_set_due'); ck('쌓인 오답 열 번 다 쓴 날도 열림', r.ok && r.try, r); localStorage.setItem(DB, b0); reset();
  /* ---- 외우기 · 듣기 · 녹음 */
  const ks = T('lec_set_items', { p_set: v.id }).items.slice(0, 3).map(x => x.k), mk = {}; ks.forEach((k, i) => { mk[k] = i % 2; }); r = T('lec_set_card', { p_set: v.id, p_marks: mk }); ck('외우기 표시', r.ok && st.prog.length === 1, r);
  const li = T('lec_more').lis.filter(x => !x.me)[0]; r = T('lec_lis_save', { p_id: li.id, p_d: { pick: Array(li.n).fill(1), end: 1 } }); ck('듣기: 풀고 채점', r.ok && st.lis.length === 1 && st.lis[0].lis === li.id && T('lec_more').lis.filter(x => x.id === li.id)[0].me.g === true, r);
  const gu = by('gu'), gk = T('lec_set_items', { p_set: gu.id }).pick[0]; r = T('lec_rec_begin', { p_set: gu.id, p_k: gk, p_mime: 'audio/webm', p_bytes: 9000, p_ms: 2000 }); ck('구문 녹음: 자리', r.ok && st.rec.some(x => x.id === r.id && x.st === 'wait'), r); r = T('lec_rec_done', { p_id: r.id }); ck('구문 녹음: 파일 없이도 «냈어요»', r.ok && r.st === 'sent', r); ck('구문 녹음: 목록도 낸 것으로', by('gu').me.recs.some(x => x.k === gk && x.st === 'sent'), by('gu').me.recs);
T('lec_set_items', { p_set: v.id }).items.some(x => { r = T('lec_rx_begin', { p_set: v.id, p_kind: 'vo', p_k: x.k, p_mime: 'audio/webm', p_bytes: 9000, p_ms: 2000, p_wv: '', p_seg: null }); return r.ok; }); ck('어휘 말하기: 자리', r.ok, r); r = T('lec_rec_done', { p_id: r.id }); ck('어휘 말하기: 냈어요', r.ok, r); reset();
  /* ---- 장면 담기 · 과제 · 질문 · 히즈톡 · 한마디 */
  const L0 = T('lec_home').lectures.filter(x => !x.ended)[0]; r = T('lec_mark_set', { p_lecture: L0.id, p_at: 100, p_on: true }); ck('장면 담기', r.ok && st.mark.length === (D().mark || []).filter(x => x.sid === S).length + 1, r); r = T('lec_mark_set', { p_lecture: L0.id, p_at: 100, p_on: false }); ck('장면 빼기 = 상태는 배열 그대로(처음 수)', r.ok && Array.isArray(st.mark) && st.mark.length === (D().mark || []).filter(x => x.sid === S).length, st.mark);
  const j = T('lec_feed_me').j.filter(x => x.kind === 'd')[0], pl = (j.body.prepLines || []).map(x => x.t || x)[0]; r = T('lec_hk_tap', { p_cls: j.cls, p_dk: j.dk, p_t: String(pl).replace(/^\s*\d+\.\s*/, ''), p_v: 1 }); ck('과제 시작', r.ok && r.s && st.hk.length === 1, [r, pl]); r = T('lec_hk_tap', { p_cls: j.cls, p_dk: j.dk, p_t: st.hk ? st.hk[0].t : '', p_v: 2 }); ck('과제 완료', r.ok && r.e, r);
  r = T('lec_ask', { p_lecture: L0.id, p_at: 10, p_body: '여기가 왜 분사예요', p_private: true, p_kind: 'content', p_parent: null }); ck('질문', r.ok && st.qna.length === 1, r); const q1 = r.id; r = T('lec_ask', { p_lecture: L0.id, p_at: null, p_body: '하나 더요', p_private: true, p_kind: 'content', p_parent: q1 }); ck('질문에 이어 쓰기', r.ok && st.qna.length === 2, r); r = T('lec_qdel', { p_id: q1 }); ck('이 창에서 쓴 질문은 지워짐', r.ok, r);
  const rq = D().qna.filter(x => x.sid === S && !x.parent)[0]; if (rq) { r = T('lec_qdel', { p_id: rq.id }); ck('학생이 쓴 질문은 못 지움(preview)', r.err === 'preview' && last.ok, r); } else ck('학생이 쓴 질문은 못 지움(preview)', false, '연습 자료에 질문이 없음');
  r = T('lec_voice_put', { p_cat: 'talk', p_body: '요즘 잘 지내요', p_who: 's', p_whn: '', p_parent: null, p_cid: null }); ck('히즈톡 쓰기', r.ok && st.voice.length === 1 && !/"kh"/.test(J(st)), r); ck('히즈톡 목록에 보임(다음 부름에도)', T('lec_voice_me').items.length === 1, last.r); r = T('lec_voice_del', { p_id: st.voice[0].id }); ck('이 창에서 쓴 히즈톡은 지워짐', r.ok && !T('lec_voice_me').items.length, r);
  { const V = (b, q) => T('lec_voice_put', { p_cat: 'ask', p_body: b, p_who: 's', p_whn: '', p_parent: q, p_cid: null }), a = V('네', null), b = V('답 전에 이어서', a.id), m = (T('lec_voice_me').items || [])[0]; ck('히즈톡 이어 쓰기: 답이 오기 전에도 같은 이야기에(12-30)', a.ok && b.ok && m && m.rows.length === 2 && m.can_more === true && m.who === 's', [a, b, m]); }
  r = M.rpc('lec_voice_put', { p_key: key, p_cat: 'talk', p_body: '진짜로 쓴 글', p_who: 's', p_whn: '', p_parent: null, p_cid: null });
  { const k2 = M.rpc('lec_login', { p_name: '이바다', p_pin: '2345', p_dev: 't' }).key, w = M.rpc('lec_voice_put', { p_key: k2, p_cat: 'talk', p_body: '진짜로 쓴 글', p_who: 's', p_whn: '', p_parent: null, p_cid: null }); reset(); e = T('lec_voice_del', { p_id: w.id }); ck('학생이 쓴 히즈톡은 못 지움(preview)', w.ok && e.err === 'preview' && last.ok, [w, e]); ck('학생이 쓴 히즈톡은 안 보임', !T('lec_voice_me').items.length); }
  r = T('lec_cheer_put', { p_w: 2 }); ck('한마디', r.ok && st.cheer.length === 1 && T('lec_family', { p_who: 'p' }).cheer.w === 2, r); reset();
  /* ---- 이상한 상태 */
  const bad = (n, s) => { const b = raw(), x = M.seeTry(S, 'lec_set_home', {}, s); ck('이상한 상태: ' + n + ' = state', x.ok === false && x.err === 'state' && raw() === b, x); };
  { const b = raw(), t = row('dd', S, '00000000-0000-4000-8000-0000000000ff', 'test', today); delete t.sid; const x = M.seeTry(S, 'lec_set_home', {}, { prog: [{ set_id: t.set_id, cards: {}, kn: [], tn: 1, best: 1, f1: 1, last_sc: 1, pass_at: null }], try: [t], lis: [{ lis: 'zz', pick: null }], mark: [{ l: 'zz', t: 1, at: '' }], qna: [{ id: t.id, lecture_id: 'zz', parent: null, body: 'x' }] }); ck('안 열린 세트 · 없는 듣기 · 강의의 줄 = 말없이 뺌', x.ok && J(x.st) === '{"mark":[]}' && raw() === b, x.st || x); }
  { const b = raw(); M.seeBusy(1); const x = M.seeTry(S, 'lec_set_home', {}, null), y = M.seeTry(S, 'lec_set_home', {}, null); ck('학생이 쓰는 중 = busy · 저장본 그대로 · 다음은 됨', x.err === 'busy' && y.ok && raw() === b, x); }
  bad('배열', []); bad('글자', 'x'); bad('모르는 칸', { zzz: [] }); bad('줄이 아님', { try: [1] }); bad('배열이 아님', { mark: {} }); bad('이름표가 든 줄', { mark: [{ sid: 's2001|한겨울', l: L0.id, t: 1, at: '' }] });
  put(d => { d.stry.push(row('aa', 's2001|한겨울', v.id, 'test', today)); d.qna.push({ id: '00000000-0000-4000-8000-0000000000bb', lecture_id: L0.id, parent: null, sid: 's2001|한겨울', sname: '한겨울', body: 'x', private: true, kind: 'content', stu_seen: false, deleted: false, created_at: new Date().toISOString() }); });
  { const t = JSON.parse(J(D().stry.filter(x => x.id.slice(-2) === 'aa')[0])); delete t.sid; bad('남의 시험판', { try: [t] }); }
  bad('남의 질문을 부모로', { qna: [{ id: '00000000-0000-4000-8000-0000000000cc', lecture_id: L0.id, parent: '00000000-0000-4000-8000-0000000000bb', body: 'x' }] }); bad('1.5MB 넘음', { hk: [{ cls: 'c', dk: '2026-01-01', t: 'x'.repeat(1600000), s: null, e: null }] });
  localStorage.setItem(DB, b0); me('benjamin'); ck('부를 때마다 저장본 그대로', moved === 0, moved);
  window.__lecNoTry = 1; let c = 0; try { M.seeTry(S, 'lec_home', {}, null); } catch (x) { c = x.status; } window.__lecNoTry = 0; ck('옛 서버 흉내 = 404', c === 404, c);
  return out;
})()
"""


def shot(p, n):
    if SHOT: os.makedirs(SHOT, exist_ok=True); p.screenshot(path=os.path.join(SHOT, 'try_' + n + '.png'))


class Try(Real):
    """해 보기가 되는 서버. st = 서버가 마지막에 준 상태(창은 이것을 그대로 돌려줘야 맞음) · live = 지금 가 있는 물음 수(하나를 넘으면 안 됨 · 상태가 빈 읽기만 따로 par 로 셈)"""
    def __init__(self, R, w=1280, h=900, pre='', flags=Q, seed='', who='benjamin'):
        super().__init__(R, who, w, h, flags, 'window.__lecNoTry = 0;' + pre)
        self.hp.evaluate("() => { window.__lecNoTry = 0; }")
        if seed: self.hp.evaluate("s => { const d = JSON.parse(localStorage.getItem('lec-demo-v1')); (new Function('d', s))(d); localStorage.setItem('lec-demo-v1', JSON.stringify(d)); }", seed)
        self.st = None; self.zero = 0; self.live = self.most = self.par = self.pmost = 0; self.slow = 0; self.lose = 0; self.busy = 0; self.brk = 0; self.nst = 0; self.b0 = self.db(); self.seen = []
        T = lambda q: q.url.endswith('/rpc/lec_see_try')
        self.c.on('request', lambda q: T(q) and self.cnt(q, 1)); self.c.on('requestfinished', lambda q: T(q) and self.cnt(q, -1)); self.c.on('requestfailed', lambda q: T(q) and self.cnt(q, -1))
    def cnt(self, q, n):
        a = json.loads(q.post_data or '{}')
        if a.get('p_fn') in READ and not a.get('p_st'): self.par += n; self.pmost = max(self.pmost, self.par)   # 해 본 것이 없을 때의 읽기 = 겹쳐 물어도 됨
        else: self.live += n; self.most = max(self.most, self.live)
    def net(self, r):
        q = r.request; path = q.url[len(SU):].split('?')[0] if q.url.startswith(SU) else ''
        if path != '/rest/v1/rpc/lec_see_try' or self.mode is not None: return super().net(r)
        a = json.loads(q.post_data or '{}'); ar = a.get('p_args') or {}; st = a.get('p_st'); fn = a.get('p_fn'); rec = {'m': 'POST', 'p': path, 'fn': fn, 'a': ar}; self.log.append(rec); self.seen.append(fn)
        if st is None and self.st: self.zero += 1; self.st = None
        if sorted(a) != ['p_args', 'p_fn', 'p_sid', 'p_st'] or fn not in READ | DO or 'p_key' in ar or 'p_box' in ar or q.headers.get('authorization', '') != 'Bearer T-' + self.who: self.bad.append(rec)
        if (st or {}) != (self.st or {}): self.bad.append({'fn': fn, 'why': '서버가 준 상태와 다른 것을 보냄'})
        if self.busy: self.busy -= 1; r.fulfill(status=200, headers=CORS, content_type='application/json', body='{"ok":false,"err":"busy"}'); return True
        if self.brk: self.brk -= 1; self.nst += 1; r.fulfill(status=200, headers=CORS, content_type='application/json', body='{"ok":false,"err":"state"}'); return True
        v = self.hp.evaluate("([s, f, a, t]) => { try { return { v: LecMock.seeTry(s, f, a, t) }; } catch (e) { return { st: e.status || 500 }; } }", [a['p_sid'], fn, ar, st])
        if self.lose and fn == self.lose: self.lose = 0; r.abort('connectionfailed'); return True
        if 'v' in v and v['v'].get('ok'): self.st = v['v'].get('st')
        if self.slow: time.sleep(self.slow)
        r.fulfill(status=200 if 'v' in v else v['st'], headers=CORS, content_type='application/json', body=json.dumps(v['v'] if 'v' in v else {'code': 'X', 'message': 'no'})); return True
    def b0_lec(self): return self.hp.evaluate("() => LecMock.db().lecture[0].id")
    def same(self, n): ck(n + ' = 학생 자료 한 글자도 그대로', self.db() == self.b0, self.dif(self.b0))
    def end(self, p):
        ck('서버로 나간 것 = 해 보기 부름과 파일 주소뿐', not self.bad, self.bad[:3]); ck('쓰는 부름 · 상태를 실은 부름은 한 번에 하나씩', self.most <= 1, self.most); ck('화면 오류 0', not p._er, p._er[:3]); self.same('끝')
    def go(self, **k): p = self.open(**k); f = inner(p); f.wait_for_selector('[data-act=s1more]'); return p, f


def side(p): return p.evaluate("() => ['pvHere', 'pvHere2', 'pvReal', 'pvRealT'].map(k => { const e = document.getElementById(k); return e && !e.hidden ? e.textContent : ''; })")
def wait(p, js, ms=20000):
    try: p.wait_for_function(js, timeout=ms); return True
    except Exception: return False
def first(p):
    """«처음부터» → 새 안쪽 창"""
    f0 = inner(p); f0.evaluate("() => { window.__old = 1; }"); t = p.evaluate("() => { document.getElementById('pvRe').click(); return document.getElementById('pvReal').textContent; }")
    if t != '불러오는 중': ck('처음부터 직후 = 실제 기록 칸은 «불러오는 중»', False, t)
    for _ in range(120):
        p.wait_for_timeout(100)
        try:
            f = inner(p)
            if f.evaluate("() => !window.__old && !!document.querySelector('[data-act=s1more]')"): wait(p, "() => document.getElementById('pvReal').textContent !== '불러오는 중'"); p.wait_for_timeout(500); return f
        except Exception: pass
    raise RuntimeError('처음 화면이 안 열림')
def voc(p, f):
    if not f.locator('[data-act=s1open]:has-text("어휘")').count(): f.locator('[data-act=s1more]').click(); p.wait_for_timeout(400)
    f.locator('[data-act=s1open]:has-text("어휘")').first.click(); f.wait_for_selector('[data-act=s1test]')
NOWQ = r"""() => { const n = s => s.replace(/\s+/g, ''), v = q => { const e = document.querySelector(q); return e ? n(e.innerText) : ''; }, o = [...document.querySelectorAll('.sopt')], c = document.querySelector('[data-act=s1chk]');
  if (o.length ? o.some(e => e.disabled) : !(c && !c.disabled && document.querySelector('#sIn'))) return null; return { w: v('.sqw'), m: v('.zm'), g: v('.sqg'), o: o.map(e => e.textContent.trim()) }; }"""
PICK = "t => { const e = [...document.querySelectorAll('.sopt')].filter(e => e.textContent.trim() === t && !e.disabled)[0]; if (e) e.click(); }"
ONE = "() => { const o = document.querySelector('.sopt:not([disabled])'), i = document.querySelector('#sIn'); if (o) o.click(); else { i.value = 'x'; document.querySelector('[data-act=s1chk]').click(); } }"
PUT = "([i, b, v]) => { const x = document.querySelector(i), y = document.querySelector('[data-act=' + b + ']'); if (x && y && !y.disabled) { x.value = v; y.click(); } }"
def play(X, p, f, wrong=0, stop=None):
    """지금 열린 시험을 끝까지(wrong = 처음 몇 개를 틀림 · stop = 몇 문항만). 정답은 서버가 준 상태에서 · 화면에 뜬 문항을 보고 찾음"""
    f.wait_for_selector('.sopt, #sIn', timeout=20000, state='attached'); n = 0; N = lambda x: re.sub(r'\s+', '', x or ''); T = lambda: [x for x in (X.st or {}).get('try', []) if x['id'] == tid][0]
    H = lambda x: N(re.split(r'[\[{(<_]', x['p'])[0])[:12]; tid = [x for x in X.st['try'] if x['done_at'] is None][-1]['id']; tot = T()['n']
    while T()['got'] < tot and (stop is None or n < stop):
        g0 = T()['got']; q = None; no = n < wrong
        for _ in range(200):
            v = f.evaluate(NOWQ)
            if v:
                t = T(); left = [x for x, y in zip(t['qs'], t['ans']) if not y]
                q = ([x for x in left if (v['o'] and sorted(v['o']) == sorted(x['o'] or []) and (not v['w'] or N(x['p']) == v['w'])) or (not v['o'] and not x['o'] and (N(x['p']) == v['m'] if v['m'] else H(x) == v['g'][:len(H(x))]))] or [None])[0]
                if q: break
            elif f.evaluate("() => { const k = document.querySelector('[data-act=s1kb]'), e = k || document.querySelector('[data-act=s1next]'); if (e) e.click(); return !!k; }"): print('- 옛 세트 화면으로 열림(class-set.js 를 3초 안에 못 읽음 = 앱이 정한 길)')   # 틀린 뒤의 «다음» · 옛 화면의 «시작» 장
            p.wait_for_timeout(40)
        if not q: raise RuntimeError('%d번째 문항을 못 찾음: %s | %s' % (g0, v, body(f)[:200]))
        for k in range(300):
            if T()['got'] > g0: break
            if k % 20 == 0: f.evaluate(PICK, [x for x in q['o'] if (x == q['a']) != no][0]) if q['o'] else f.evaluate(PUT, ['#sIn', 's1chk', 'zzz' if no else q['a']])
            p.wait_for_timeout(30)
        n += 1
    p.wait_for_timeout(1500); return n
def res(p, f):
    """끝의 «틀린 문제 한 번 더»는 «그만»으로 지나 결과까지"""
    for _ in range(60):
        if f.locator('.zrs, .sres h1, .res').count(): return
        f.evaluate("() => { const e = document.querySelector('[data-act=s1next]') || document.querySelector('[data-act=s1back]'); if (e) e.click(); }"); p.wait_for_timeout(300)
def learn(X, p, f, sid):
    """외우기 한 묶음: 카드 → 고르기(하나는 일부러 틀림) → 쓰기(하나는 화면 자판으로 한 글자씩) → 세트 첫 화면"""
    it = X.hp.evaluate("([s, i]) => LecMock.see(s, 'lec_set_items', { p_set: i }).r.items.map(x => ({ w: x.w, m: x.m }))", [S, sid]); f.locator('.btn-fill[data-act=s1Zfl]').click(); f.wait_for_selector('#vCard'); c = 0
    while f.locator('[data-act=s1yes]').count() and c < 40: f.evaluate("() => { const e = document.querySelector('[data-act=s1yes]'); if (e) e.click(); }"); c += 1; p.wait_for_timeout(420)
    f.wait_for_selector('.sopt'); seen = len(X.seen); shot(p, 'm_pick'); n = w = 0; pad = False; bad1 = True
    for _ in range(400):
        v = f.evaluate("() => ({ h: !!document.querySelector('.zst'), w: (document.querySelector('.sqw') || {}).innerText || '', m: (document.querySelector('.zm') || {}).innerText || '', on: !!document.querySelector('.sopt:not([disabled]), [data-act=s1Zok]:not([disabled])') })")
        if v['h']: break
        if v['on'] and v['w']: a = [x['m'] for x in it if x['w'] == v['w'].strip()][0]; f.evaluate("([t, no]) => { const e = [...document.querySelectorAll('.sopt')].filter(e => (e.textContent.trim() === t) !== no)[0]; if (e) e.click(); }", [a, bad1]); n += 1; bad1 = False
        elif v['on'] and v['m']:
            a = [x['w'] for x in it if x['m'] == v['m'].strip()][0]
            if not pad and f.locator('#zPad').count() and re.fullmatch('[a-z]+', a):
                shot(p, 'm_write'); pad = True
                for ch in a: f.locator('#zPad [data-k="%s"]' % ch).tap(); p.wait_for_timeout(15)
                ck('화면 자판으로 친 글자 그대로', f.input_value('#zIn') == a if f.locator('#zIn').get_attribute('type') != 'hidden' else f.evaluate("() => document.querySelector('#zIn').value") == a, a); f.locator('[data-act=s1Zok]').click()
            else: f.evaluate(PUT, ['#zIn', 's1Zok', a])
            w += 1
        p.wait_for_timeout(300)
    return c, n, w, [x for x in X.seen[seen:] if x in ('lec_set_test', 'lec_set_ans')]


def t_pact():
    with Run() as R:
        X = Try(R)
        for n, ok, m in X.hp.evaluate(PACT): ck(n, ok, m)
        X.same('약속')


def t_voc():
    with Run() as R:
        X = Try(R); p, f = X.go(ls={'lec-key': 'MINE'}); k0 = keys(p)
        ck('띠 = 이름 + 해 보기 한 줄', band(p) == '이바다 학생 앱 | ' + SUB, band(p)); ck('«처음부터» 단추', p.inner_text('#pvRe') == '처음부터'); ck('옆 칸 처음 = 시험 기록이 있는 첫 세트와 그 이름', side(p) == ['아직 없음', '', '시험 83점 · 1번', '분사 · 수일치 드릴'], side(p)); shot(p, 'pc_first')
        voc(p, f); f.locator('[data-act=s1test]').first.click(); f.wait_for_selector('.sopt, #sIn', state='attached'); p.wait_for_timeout(300); ck('시험이 열림 · 옆 칸 «시험 보는 중»', side(p)[0] == '시험 보는 중', side(p)); shot(p, 'pc_test')
        n = play(X, p, f); res(p, f); s = side(p); ck('어휘 %d문항 다 맞힘 = 통과' % n, s[0] == '시험 1번 · 100점 통과' and '통과' in body(f), (s, body(f)[:200])); ck('실제 기록 칸은 그대로', s[2] == '시험 83점 · 2번' and '고1 11월' in s[3], s); shot(p, 'pc_pass'); X.same('어휘 통과')
        z = X.zero; f = first(p); s = side(p); ck('처음부터 = 해 본 것이 비워짐 · 서버에도 빈 상태로', s[0] == '아직 없음' and s[2] == '시험 83점 · 1번' and X.zero == z + 1 and not (X.st or {}), (s, X.zero, X.st)); voc(p, f)
        ck('처음부터 뒤 = 세트도 처음 그대로', '83점' in f.inner_text('.zst') and '통과까지' not in body(f), body(f)[:200]); ck('방문 기록이 안 늚(뒤로 한 번에 나감)', p.evaluate("() => history.length") <= 3, p.evaluate("() => history.length"))
        f.locator('[data-act=s1test]').first.click(); play(X, p, f, wrong=14); res(p, f); s = side(p); ck('많이 틀림 = 통과 아님', re.match(r'^시험 1번 · \d+점$', s[0]), (s, body(f)[:160])); X.same('어휘 미통과'); ck('이 기기에 적힌 것 없음(앞뒤가 같음)', keys(p) == k0, list(keys(p)))
        X.end(p); p.close(); X.st = None; p, f = X.go(); ck('닫았다 다시 열면 처음 상태', side(p)[0] == '아직 없음', side(p)); X.same('다시 열기')


SEED_PASS = "const t = d.stry, p = d.sprog.filter(x => x.sid === 's1002|이바다' && d.set.some(s => s.id === x.set_id && s.kind === 'voc'))[0]; p.pass_at = new Date().toISOString(); p.best = 95; p.tn = 4; p.kn = Object.keys(p.cards);"
SEED_FIVE = """const p = d.sprog.filter(x => x.sid === 's1002|이바다' && d.set.some(s => s.id === x.set_id && s.kind === 'voc'))[0], now = new Date().toISOString(), day = new Date(Date.now() + 324e5).toISOString().slice(0, 10);
  for (let i = 0; i < 5; i += 1) d.stry.push({ id: '00000000-0000-4000-8000-00000000000' + i, sid: p.sid, set_id: p.set_id, kind: 'test', day, n: 1, qs: [{ k: 'zz', f: 'w', p: '', o: null, a: 'x', x: '', pt: '' }], ans: [{ v: 'x', r: true, at: now }], got: 1, sc: 1, created_at: now, done_at: now, drawn: false });"""
def t_again():
    with Run() as R:
        X = Try(R, 390, 844, seed=SEED_PASS); p, f = X.go(); voc(p, f); ck('통과한 세트 = 실제 기록 «시험 95점 통과 · 4번»', side(p)[2] == '시험 95점 통과 · 4번', side(p)); ck('통과한 세트 = 글자 단추 «시험 다시 보기»', f.locator('.ztx[data-act=s1test]:has-text("시험 다시 보기")').count() == 1, body(f)[-200:]); shot(p, 'm_again'); f.locator('.ztx[data-act=s1test]').click()
        f.wait_for_selector('.sopt, #sIn', state='attached'); t = X.st['try'][-1]; ck('통과한 세트도 시험이 처음부터 전체 문항(%d)' % t['n'], t['n'] == 42 and side(p)[0] == '시험 보는 중', (t['n'], side(p))); play(X, p, f, stop=3); X.same('통과한 세트'); X.end(p); X.c.close(); X.hp.context.close()
        X = Try(R, 390, 844, seed=SEED_FIVE); p, f = X.go(); voc(p, f); f.locator('[data-act=s1test]').first.click(); ck('오늘 다섯 번 다 쓴 세트도 시험이 열림', wait(f, "() => document.querySelector('.sopt, #sIn')"), body(f)[:200]); play(X, p, f, stop=2); X.same('다섯 번 다 쓴 세트'); X.end(p)


def t_gram():
    with Run() as R:
        X = Try(R, 390, 844); p, f = X.go(); G = '[data-act=s1open]:has-text("문법") >> nth=0'
        f.locator(G).click(); play(X, p, f, wrong=5); res(p, f); s = side(p); shot(p, 'm_gram'); ck('문법 = 풀고 통과 아님', re.match(r'^시험 1번 · \d+점$', s[0]) and s[2] == '시험 83점 · 1번', (s, body(f)[:200])); X.same('문법')
        f.locator('[data-act=s1back], [data-act=list]').first.click(); p.wait_for_timeout(900); f.locator(G).click(); play(X, p, f); res(p, f); s = side(p); ck('같은 날 바로 또 봄 = 통과', s[0] == '시험 2번 · 100점 통과', (s, body(f)[:200])); X.same('문법 두 번째')
        f = first(p); f.locator('[data-act=s1due]').first.click(); n = play(X, p, f, wrong=1); s = side(p); ck('쌓인 오답 %d문항 끝까지' % n, s[0] == '쌓인 오답', (s, body(f)[:200])); X.same('쌓인 오답'); X.end(p)


SEED_NEW = "const s = d.set.filter(s => s.kind === 'voc').map(s => s.id), p = d.sprog.filter(x => x.sid === 's1002|이바다' && s.includes(x.set_id))[0]; d.sprog = d.sprog.filter(x => x !== p); d.stry = d.stry.filter(x => x.set_id !== p.set_id || x.sid !== p.sid);"
def t_mem():
    with Run() as R:
        X = Try(R, 390, 844, seed=SEED_NEW); p, f = X.go(); k0 = keys(p); voc(p, f); sid = X.hp.evaluate("s => LecMock.see(s, 'lec_set_home', {}).r.sets.filter(x => x.kind === 'voc')[0].id", S); ck('처음 여는 세트 = 1–10 외우기', '1–10 외우기' in body(f), body(f)[-200:]); shot(p, 'm_home')
        c, n, w, t = learn(X, p, f, sid); ck('외우기 열 장 → 고르기 → 쓰기 → 첫 화면', 10 <= c <= 13 and n >= 11 and w >= 10 and '11–20 외우기' in body(f), (c, n, w, body(f)[-200:])); ck('외우기 · 고르기 · 쓰기에서 시험 부름 0', not t, t)
        ck('옆 칸 «외우기» · 실제 기록은 그대로 없음', side(p)[0] == '외우기' and side(p)[2] != '시험 100점 통과 · 1번', side(p)); ck('막는 글이 안 뜸', not toast(f), toast(f)); X.same('외우기 한 묶음')
        f.locator('[data-act=s1test]').last.click(); n = play(X, p, f); res(p, f); ck('바로 시험 %d문항 끝까지 = 통과' % n, n == 42 and side(p)[0] == '시험 1번 · 100점 통과', (n, side(p), body(f)[:160])); X.same('외운 뒤 시험')
        f = first(p); voc(p, f); ck('처음부터 뒤 = 다시 1–10 외우기', '1–10 외우기' in body(f) and side(p)[0] == '아직 없음', (body(f)[-200:], side(p))); ck('이 기기에 적힌 것 없음(앞뒤가 같음)', keys(p) == k0, list(keys(p))); X.end(p)


SEED_TIME = "d.set.forEach(s => { if (s.kind === 'voc' || s.kind === 'gram') s.ans_t = 1; });"
def t_time():
    with Run() as R:
        X = Try(R, 390, 844, seed=SEED_TIME); p, f = X.go(); k0 = keys(p); voc(p, f); f.locator('[data-act=s1test]').first.click(); f.wait_for_selector('#zTm'); shot(p, 'm_time'); ck('아무것도 안 함 = 시간이 다 돼 저절로 보냄', wait(f, "() => /시간이 다 됐어요/.test(document.body.innerText)", 30000), body(f)[:200]); t = X.st['try'][-1]; ck('답을 안 쓴 것으로 한 번만', [x['v'] for x in t['ans'] if x] == ['-'] and X.seen.count('lec_set_ans') == 1, (t['ans'][:3], X.seen[-3:]))
        play(X, p, f, stop=2); m = f.evaluate("() => localStorage.getItem('lec-set-tm') || ''"); ck('답 시간은 창 안 메모리에만 · 이 기기에는 안 적힘', bool(m) and keys(p) == k0 and p.evaluate("() => localStorage.getItem('lec-set-tm')") is None, (m[:60], list(keys(p)))); p.wait_for_timeout(300)
        f.locator('[data-act=s1back]').first.click(); ck('나갔다 와도 이어서', wait(f, "() => /이어서 시험 보기/.test(document.body.innerText)"), body(f)[-200:]); f.locator('.btn-fill[data-act=s1test]').click(); f.wait_for_selector('#zTm'); n0 = X.st['try'][-1]['got']; X.busy = 2; q = X.seen.count('lec_set_ans'); p.wait_for_timeout(500); f.evaluate(ONE); wait(f, "() => /다시 보내기/.test(document.body.innerText)", 30000); ck('시험 중 두 번 다 busy = 그 화면의 한 줄과 «다시 보내기»(덮는 글 없음)', not toast(f) and '잠시 뒤 다시' in body(f) and X.st['try'][-1]['got'] == n0 and '다시 보내기' in body(f) and X.seen.count('lec_set_ans') == q + 2, (X.seen[-4:], body(f)[-200:])); shot(p, 'm_resend')
        f.locator('[data-act=s1Zre]').click(); ck('다시 보내기 = 이어짐', wait(f, "() => !/다시 보내기/.test(document.body.innerText)") and X.st['try'][-1]['got'] == n0 + 1, X.seen[-3:]); X.same('답 시간')
        f = first(p); ck('처음부터 뒤 = 답 시간 적은 것도 없음', f.evaluate("() => localStorage.getItem('lec-set-tm')") is None); f.locator('[data-act=s1open]:has-text("문법") >> nth=0').click(); ck('답 시간이 있는 문법 = 시작 화면 한 장', wait(f, "() => /안에 답해요/.test(document.body.innerText)"), body(f)[:200]); f.locator('.btn-fill[data-act=s1test]').click(); play(X, p, f, stop=2); X.end(p)


def t_twice():
    with Run() as R:
        X = Try(R, 390, 844); X.slow = .3; p, f = X.go(); voc(p, f); n = X.seen.count('lec_set_test'); f.evaluate("() => { const b = [...document.querySelectorAll('[data-act=s1test]')][0]; b.click(); b.click(); }"); f.wait_for_selector('.sopt, #sIn', state='attached'); p.wait_for_timeout(700); ck('시험을 두 번 이어 누름 = 한 번만 엶', X.seen.count('lec_set_test') == n + 1 and len([x for x in X.st['try'] if not x['done_at']]) == 1, X.seen[-4:])
        f.evaluate("() => { const b = document.querySelector('.sopt'); if (b) { b.click(); b.click(); document.querySelectorAll('.sopt')[1].click(); } }"); p.wait_for_timeout(1200); ck('보기를 세 번 이어 누름 = 답 하나', X.seen.count('lec_set_ans') == 1 and X.st['try'][-1]['got'] == 1, X.seen[-4:]); ck('부름은 한 번에 하나씩', X.most <= 1, X.most)
        f.evaluate("() => { const b = document.querySelector('[data-act=s1back]'); b.click(); b.click(); }"); p.wait_for_timeout(1200); ck('나가기를 두 번 누름 = 화면이 비지 않음', len(body(f)) > 30 and not p._er, (body(f)[:100], p._er)); p.evaluate("() => { const b = document.getElementById('pvRe'); b.click(); b.click(); }"); p.wait_for_timeout(2500); f = inner(p); ck('«처음부터»를 두 번 누름 = 처음 화면', wait(f, "() => !!document.querySelector('[data-act=s1more]')") and side(p)[0] == '아직 없음', side(p)); X.slow = 0; X.most = 0; X.end(p)


def t_lis():
    with Run() as R:
        X = Try(R, 390, 844); p, f = X.go(); f.locator('[data-act=s1more]').click(); f.locator('[data-act=s1lis]').nth(1).click(); f.wait_for_selector('[data-l=p1]', timeout=15000)
        for i in range(17): f.locator('#lsN button').nth(i).click(); f.locator('[data-l=p%d]' % (i % 5 + 1)).click(); p.wait_for_timeout(40)
        f.locator('[data-l=end]').click(); ck('듣기 = 풀고 채점까지', wait(f, "() => /채점 끝/.test(document.body.innerText)"), body(f)[:200]); ck('듣기 소리 주소 = 지금 길 그대로', any(x.get('fn') == 'sign' for x in X.log)); ck('옆 칸 «듣기»', side(p)[0] == '듣기', side(p)); shot(p, 'm_lis'); X.same('듣기'); X.end(p)


def t_rec(kind='gu'):
    with Run() as R:   # 가짜 마이크 = 2.6초 말하고 2.9초 쉼
        R.br.close(); R.br = R.pw.chromium.launch(args=['--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream', '--autoplay-policy=no-user-gesture-required', '--mute-audio', '--use-file-for-fake-audio-capture=' + wav('see_try', [(0.5, 0), (2.6, 1), (2.4, 0)])])
        X = Try(R, 390, 844, pre=SAY); p, f = X.go(); ck('안쪽 창에 마이크가 열려 있음', 'microphone' in (p.get_attribute('iframe.pvf', 'allow') or ''))
        if kind == 'gu': f.locator('[data-act=s1open]:has-text("구문") >> nth=0').click(); p.wait_for_timeout(700)
        else: voc(p, f); f.locator('[data-act=s1rx]').click()
        U = lambda js, ms=20000: wait(f, "() => { const s = window.LecRec && LecRec.st(); return s && (%s); }" % js, ms)
        if kind == 'gu' and wait(f, "() => !!document.querySelector('[data-act=s1Zgu]')", 6000): f.locator('.btn-fill[data-act=s1Zgu]').click()
        if not U("s.mode === 'start'", 6000) and f.locator('[data-act=s1torec]').count(): f.locator('[data-act=s1torec]').first.click(); U("s.mode === 'start'")
        f.click('.rx-w > .rx-go'); ck('녹음이 시작됨', U("s.live === 'live'"), body(f)[:200]); ck('한 개는 말함', U("s.said.length >= 1", 25000), f.evaluate("() => JSON.stringify(LecRec.st())")[:200])
        for _ in range(70):
            if f.evaluate("() => LecRec.st().mode === 'end'"): break
            f.evaluate("() => { const b = document.querySelector('.rx-ls [data-a=skip]'); if (b) b.click(); }"); p.wait_for_timeout(250)
        p.wait_for_timeout(600); shot(p, 'm_rec_' + kind); f.click('.rx-w > .rx-go'); p.wait_for_timeout(500)
        if f.locator('.rx-ask [data-a=yes]').count(): f.click('.rx-ask [data-a=yes]')
        ck('보내기까지 됨(파일은 어디에도 안 올라감)', wait(p, "() => /녹음 \\d+번/.test(document.getElementById('pvHere').textContent)") and any(x['st'] == 'done' for x in X.st.get('rec', [])), (side(p), X.seen[-5:], body(f)[:200])); X.same('녹음'); X.end(p)
        ck('녹음 파일 올리기 0', not [u for u in X.c._out if 'lec-rec' in u], X.c._out[-3:])


def t_say(): t_rec('vo')


def t_write():
    with Run() as R:
        X = Try(R, 390, 844); p, f = X.go(); f.locator('[data-act=say]').click(); ck('히즈톡이 열림', wait(f, "() => document.querySelector('[data-act=vowho]')"), body(f)[:200]); f.locator('[data-act=vowho]').first.click(); f.fill('textarea', '요즘 잘 지내요'); f.locator('[data-act=vosend]').click()
        ck('히즈톡 = 보내기까지', wait(p, "() => document.getElementById('pvHere').textContent === '히즈톡'") and '요즘 잘 지내요' in body(f), (side(p), body(f)[:200])); X.same('히즈톡')
        f.fill('textarea', '하나 더 쓸게요'); f.locator('[data-act=vosend]').click(); ck('히즈톡 = 답을 기다리지 않고 이어 쓰기까지(12-30 · 같은 이야기)', wait(f, "() => [...document.querySelectorAll('.vo-m .vo-r:not(.vo-p) .vo-b')].map(e => e.textContent).join('|') === '요즘 잘 지내요|하나 더 쓸게요'") and not f.locator('.vo-fx').count() and len(X.st.get('voice', [])) == 2 and X.st['voice'][1]['parent'] == X.st['voice'][0]['id'], (body(f)[:200], X.st.get('voice'))); X.same('히즈톡 이어 쓰기')
        f = first(p); f.locator('a[data-act=go][href^="#v="]').first.click(); f.wait_for_selector('[data-act=tab]:has-text("질문")'); p.wait_for_timeout(500); f.locator('[data-act=tab]:has-text("질문")').click(); f.fill('#qBody', '여기가 왜 분사예요'); f.locator('[data-act=post]').click()
        ck('질문 = 올리기까지', wait(p, "() => document.getElementById('pvHere').textContent === '질문'"), (side(p), body(f)[-300:])); p.wait_for_timeout(900); ck('올린 질문이 보임', '여기가 왜 분사예요' in body(f), body(f)[-300:]); X.same('질문')
        f.locator('[data-act=del]').first.click(); f.locator('[data-act=delyes]').first.click(); p.wait_for_timeout(900); ck('내가 쓴 질문은 지워짐', '여기가 왜 분사예요' not in body(f) and not toast(f), (toast(f), body(f)[-300:]))
        X.end(p)


def t_hw():
    with Run() as R:
        X = Try(R, 390, 844); p, f = X.go(); f.locator('[data-act=jr]').click(); f.locator('[data-act=hkg]').first.click(); ck('과제 시작', wait(p, "() => document.getElementById('pvHere').textContent === '과제'") and '진행 중' in body(f), (side(p), body(f)[:200])); X.same('과제 시작')
        p.wait_for_timeout(700); b0 = f.evaluate("() => [...document.querySelectorAll('[data-act=hkg],[data-act=hkc]')].map(e => e.dataset.act + e.dataset.hk + e.innerText + (e.getAttribute('aria-label') || '')).join(' / ')"); f.locator('[data-act=hkg]').first.click(); p.wait_for_timeout(1200); ck('과제 완료', any(x.get('e') for x in X.st.get('hk', [])), (X.st.get('hk'), b0, X.seen[-3:], toast(f))); X.same('과제 완료')
        r = f.evaluate("async () => { const r = await window.Lec.cheerPut('0', 2).catch(e => String(e)); return JSON.stringify(r); }") if f.evaluate("() => typeof window.Lec.cheerPut === 'function'") else f.evaluate("""async u => { const r = await fetch(u + '/rest/v1/rpc/lec_cheer_put', { method: 'POST', body: JSON.stringify({ p_key: '0', p_w: 2 }) }); return await r.text(); }""", SU)
        ck('한마디(보호자 화면의 부름)', '"ok":true' in r.replace(' ', '') and X.st.get('cheer') and '한마디' in ' '.join(side(p)), (r, side(p))); X.same('한마디'); X.end(p)


def t_block():
    with Run() as R:
        X = Try(R, 390, 844); p, f = X.go(); n = -1
        while n != len(X.log): n = len(X.log); p.wait_for_timeout(3000)   # 첫 화면의 늦은 읽기가 다 끝난 뒤부터 셈
        W = {'logout': '닫으려면 맨 위 ×를 눌러 주세요.', 'kidout': '닫으려면 맨 위 ×를 눌러 주세요.', 'out': '닫으려면 맨 위 ×를 눌러 주세요.', 'agree': '아직 동의 전이에요. 학생이 자기 휴대폰에서 동의하면 볼 수 있어요.'}; no = []
        for a in 'agree logout kidout out kid kidadd meal alon alstep alhow pwa mepwa pwainstall pwakakao ivgo ivre ivlog ivend'.split():
            f.evaluate("a => { const t = document.getElementById('pvToast'); if (t) t.className = 'pvtoast'; const b = document.createElement('button'); b.setAttribute('data-act', a); document.getElementById('app').appendChild(b); b.click(); b.remove(); }", a)
            if toast(f) != W.get(a, BLK): no.append((a, toast(f)))
        ck('막는 단추 열여덟 = 까닭 한 줄', not no, no); ck('막은 단추는 서버에 안 물음', len(X.log) == n, [x.get('fn') for x in X.log[n:]])
        r = f.evaluate("""async u => { const o = {}, g = async (n, b) => { const t = document.getElementById('pvToast'); if (t) t.className = 'pvtoast'; const r = await fetch(u + '/rest/v1/rpc/' + n, { method: 'POST', body: JSON.stringify(b || {}) }); return [await r.json(), t && / on/.test(t.className) ? t.textContent : '']; };
            for (const n of ['lec_beat', 'lec_beat2', 'lec_push_save', 'lec_feed_seen', 'lec_consent', 'lec_family_add']) o[n] = await g(n); const z = await fetch(u + '/storage/v1/object/lec-rec/a/b.webm', { method: 'POST', body: new Blob(['x']) }); o.up = z.status; try { await fetch(u + '/storage/v1/object/lec-pdf/a.pdf', { method: 'POST', body: 'x' }); o.pdf = 1; } catch (e) { o.pdf = 0; } try { await fetch('class.html', { method: 'HEAD' }); o.head = 1; } catch (e) { o.head = 0; } return o; }""", SU)
        ck('본 시간 · 알림 = 말없이 안 보냄', all(r[k][1] == '' and r[k][0].get('ok') is False for k in ('lec_beat', 'lec_beat2', 'lec_push_save')), r); ck('소식 읽음 = 이 창에서만', r['lec_feed_seen'] == [{'ok': True}, ''], r); ck('동의 같은 모르는 쓰기 = 한 줄', r['lec_consent'][1] == BLK, r['lec_consent']); ck('녹음 올리기 = 보내지 않고 200 · 다른 올리기는 막음 · 새 배포 확인도 안 함', (r['up'], r['pdf'], r['head']) == (200, 0, 0), r)
        f.locator('a[data-act=go][href^="#v="]').first.click(); p.wait_for_timeout(1500); f.evaluate("() => { document.dispatchEvent(new Event('visibilitychange')); window.dispatchEvent(new Event('pagehide')); }"); p.wait_for_timeout(500); ck('강의를 열고 떠나도 본 시간 부름 0', not [x for x in X.log if 'beat' in str(x)], X.seen[-5:]); X.end(p)


def t_line():
    with Run() as R:
        X = Try(R, 1280, 860); X.slow = .25; p, f = X.go(); p.wait_for_timeout(1500); ck('첫 화면의 읽기는 겹쳐 물음(하나씩 기다리지 않음)', X.pmost >= 4 and X.most <= 1 and side(p)[0] == '아직 없음', (X.pmost, X.most)); a = "u => { const q = (n, b) => fetch(u + '/rest/v1/rpc/' + n, { method: 'POST', body: JSON.stringify(Object.assign({ p_key: '0' }, b)) }).then(r => r.json()); return Promise.all([1, 2, 3].map(w => q('lec_cheer_put', { p_w: w })).concat([q('lec_set_home', {}), q('lec_family', { p_who: 'p' })])); }"
        r = f.evaluate(a, SU); ck('한꺼번에 다섯을 물어도 차례대로 · 마지막 것이 남음', r[4]['cheer']['w'] == 3 and X.most <= 1, (r[4], X.most)); X.same('차례')
        X.slow = 1.2; f.evaluate("u => { window.__z = []; for (const w of [1, 2]) fetch(u + '/rest/v1/rpc/lec_cheer_put', { method: 'POST', body: JSON.stringify({ p_key: '0', p_w: w }) }).then(r => r.json()).then(r => window.__z.push(r), () => 0); }", SU); p.wait_for_timeout(150); p.click('#pvRe'); X.slow = 0; p.wait_for_timeout(3500); f = inner(p); f.wait_for_selector('[data-act=s1more]')
        ck('묻는 중에 «처음부터» = 늦은 답이 새 상태를 안 덮음', side(p)[0] == '아직 없음' and f.evaluate("u => fetch(u + '/rest/v1/rpc/lec_family', { method: 'POST', body: JSON.stringify({ p_key: '0', p_who: 'p' }) }).then(r => r.json())", SU).get('cheer') is None, side(p)); X.most = 0
        voc(p, f); f.locator('[data-act=s1test]').first.click(); f.wait_for_selector('.sopt, #sIn', state='attached'); play(X, p, f, stop=1); st = json.dumps(X.st); X.lose = 'lec_set_card'; f.evaluate("u => fetch(u + '/rest/v1/rpc/lec_set_card', { method: 'POST', body: '{\"p_set\":\"x\"}' }).catch(() => 0)", SU); p.wait_for_timeout(400); ck('답을 잃어도 창의 상태는 그대로 · 이어서 됨', json.dumps(X.st) == st and f.evaluate("u => fetch(u + '/rest/v1/rpc/lec_set_home', { method: 'POST', body: '{}' }).then(r => r.json())", SU).get('ok'), X.bad[:2]); X.same('끊김')
        X.mode = 401; f.evaluate("u => fetch(u + '/rest/v1/rpc/lec_set_home', { method: 'POST', body: '{}' }).then(r => r.status)", SU); p.wait_for_timeout(200); ck('해 보는 중 로그인이 풀림 = 한 줄', '로그인이 풀렸어요' in toast(f), toast(f)); X.mode = None; X.bad = [x for x in X.bad if x.get('p') != '/rest/v1/rpc/lec_see_try']; ck('화면 오류 0', not p._er, p._er)


SIZE = r"""() => { const o = [], W = innerWidth, r = e => e.getBoundingClientRect(); if (document.documentElement.scrollWidth > W) o.push('가로 넘침 ' + document.documentElement.scrollWidth);
  document.querySelectorAll('.pvb b, .pvs2, .pvb button, .pvside p').forEach(e => { if (!e.offsetWidth) return; const c = getComputedStyle(e), t = e.innerText.trim(), q = r(e); if (parseFloat(c.fontSize) < 12) o.push('작은 글 ' + t); if (t && e.scrollWidth > e.clientWidth + 1 && c.overflow !== 'visible') o.push('잘림 ' + t + ' ' + e.scrollWidth + '>' + e.clientWidth); if (q.left < 0 || q.right > W + .5) o.push('밖 ' + t); });
  document.querySelectorAll('.pvb button').forEach(e => { if (!e.offsetWidth) return; const q = r(e), a = getComputedStyle(e, ':after'), h = q.height - (parseFloat(a.top) || 0) - (parseFloat(a.bottom) || 0); if (h < 43.5 || q.width < 43.5) o.push('작은 단추 ' + e.innerText + ' ' + q.width + 'x' + h); });
  const s = document.getElementById('pvSide'), f = document.querySelector('iframe'); if (!s || !f) return ['칸 없음']; const a = r(s), b = r(f); if (a.left < b.right - .5 && b.left < a.right - .5 && a.top < b.bottom - .5 && b.top < a.bottom - .5) o.push('옆 칸이 앱을 덮음 ' + JSON.stringify([a, b])); if (r(document.querySelector('.pvb')).bottom > a.top + .5) o.push('띠와 겹침'); return o; }"""
def t_busy():
    with Run() as R:
        C = "u => fetch(u + '/rest/v1/rpc/lec_cheer_put', { method: 'POST', body: JSON.stringify({ p_key: '0', p_w: 1 }) }).then(r => r.status)"
        X = Try(R, 390, 844); X.busy = 1; t = time.time(); p, f = X.go(); ck('여는 때 학생이 쓰는 중 = 저절로 한 번 더 · 열림', X.seen[:2] == ['lec_home', 'lec_home'] and band(p).endswith(SUB), X.seen[:4])
        p.wait_for_timeout(2000); n = len(X.seen); X.busy = 1; t = time.time(); r = f.evaluate(C, SU); ck('해 보는 중 busy = 0.8초 뒤 저절로 한 번 더 · 됨', r == 200 and X.seen[n:] == ['lec_cheer_put'] * 2 and time.time() - t >= .75 and not toast(f), (r, X.seen[n:], toast(f)))
        st = json.dumps(X.st); n = len(X.seen); X.busy = 2; r = f.evaluate(C, SU); p.wait_for_timeout(150); ck('두 번 다 busy = 짧은 한 줄 · 상태는 그대로', r == 503 and toast(f) == '잠시 뒤 다시 눌러 주세요.' and len(X.seen) == n + 2 and json.dumps(X.st) == st, (r, toast(f), X.seen[n:]))
        X.busy = 2; f.locator('[data-act=s1due]').first.click(); p.wait_for_timeout(1700); p.wait_for_timeout(300); ck('화면의 «다시 시도» 길로 이어짐', f.locator('button:has-text("다시")').count() > 0 or f.locator('[data-act=s1due]').count() > 0, body(f)[:200]); shot(p, 'm_busy'); X.same('busy')
        f = first(p); f.evaluate(C, SU); ck('옆 칸 «한마디»', side(p)[0] == '한마디', side(p)); z = X.zero; X.brk = 1; r = f.evaluate(C, SU); ck('state = 해 본 것을 비우고 같은 부름을 한 번 더 · 됨', r == 200 and X.zero == z + 1 and not toast(f) and side(p)[0] == '한마디', (r, X.zero - z, side(p))); n = len(X.seen); X.brk = 2; r = f.evaluate(C, SU); p.wait_for_timeout(150); ck('그래도 state = 오류 한 줄', r == 503 and '처음부터' in toast(f) and len(X.seen) == n + 2, (r, toast(f))); voc(p, f); f.locator('[data-act=s1test]').first.click(); play(X, p, f, stop=1); n = X.zero; k = len(X.seen); X.brk = 1; p.wait_for_timeout(500); f.evaluate(ONE); p.wait_for_timeout(700); ck('시험 도중 state = 비우고 다시 보내지 않음 · 까닭과 할 일을 한 줄로', X.zero == n and X.seen[k:k + 2].count('lec_set_ans') == 1 and '처음부터' in toast(f) and f.locator('button').count() > 0, (X.zero - n, X.seen[k:], side(p), toast(f), body(f)[:200])); shot(p, 'm_state'); f = first(p); ck('  «처음부터»로 이어 감', side(p)[0] == '아직 없음'); X.end(p); X.c.close()
        X.c = R.ctx(390, 844, pre=tok('benjamin') + ';window.__lecNoTry = 0;', net=X.net); X.st = None; X.busy = 2; p = X.open(wait=False); p.wait_for_function("() => /다시 눌러 주세요/.test(document.body.innerText)", timeout=15000); ck('여는 때 두 번 다 busy = 한 줄과 «다시 시도»', band(p).endswith(SUB) and p.locator('button:has-text("다시 시도")').count() == 1, body(p)[:200]); p.locator('button:has-text("다시 시도")').click(); p.wait_for_selector('iframe'); ck('다시 시도 = 열림', wait(p, "() => !!document.getElementById('pvSide')"))


WD = [a for a in sys.argv[1:] if a.isdigit()]
def t_size():
    with Run() as R:
        for w, h in ((1280, 860), (900, 760), (899, 760), (820, 1180), (390, 844), (360, 740)):
            if WD and str(w) not in WD: continue
            X = Try(R, w, h); p, f = X.go(); r = p.evaluate(SIZE); ck('%d 넘침 · 잘림 · 겹침 · 작은 단추 없음' % w, not r, r); g = p.evaluate("() => ['.pvst', '#pvSide', '.pvc1'].map(q => getComputedStyle(document.querySelector(q)).backgroundColor)"); ck('%d 띠 아래 바탕은 한 색 · 카드 #FFFDF8' % w, g == (['rgb(239, 232, 216)'] * 2 + ['rgb(255, 253, 248)'] if w >= 900 else ['rgb(239, 232, 216)', 'rgb(255, 253, 248)', 'rgba(0, 0, 0, 0)']), g); b = p.evaluate("() => { const s = document.getElementById('pvSide').getBoundingClientRect(); return [s.width, s.height, getComputedStyle(document.querySelector('.pvb')).backgroundColor]; }")
            ck('%d 옆 칸 = %s · 띠는 초록' % (w, '오른쪽' if w >= 900 else '띠 아래 한 줄'), (b[0] < 300 if w >= 900 else b[0] == w and b[1] <= 60) and b[2] == 'rgb(12, 70, 49)', b); shot(p, 'w%d' % w)
            voc(p, f); p.wait_for_timeout(700); shot(p, 'w%d_home' % w); f.locator('[data-act=s1test]').first.click(); play(X, p, f, stop=1); r = p.evaluate(SIZE); ck('%d 시험 보는 중에도' % w, not r and side(p)[0] == '시험 보는 중', (r, side(p))); shot(p, 'w%d_test' % w)
            f = first(p); f.evaluate("async ([u, l]) => { const q = (n, b) => fetch(u + '/rest/v1/rpc/' + n, { method: 'POST', body: JSON.stringify(Object.assign({ p_key: '0' }, b)) }).then(r => r.json()), s = (await q('lec_set_home', {})).sets, k = x => s.filter(y => y.kind === x)[0].id; await q('lec_set_card', { p_set: k('gu'), p_marks: {} }); await q('lec_mark_set', { p_lecture: l, p_at: 5, p_on: true }); await q('lec_set_card', { p_set: k('voc'), p_marks: {} }); await q('lec_cheer_put', { p_w: 1 }); }", [SU, X.b0_lec()]); p.wait_for_timeout(300)
            t = side(p)[0]; g = p.evaluate("() => { const e = document.getElementById('pvHere'); return e.scrollWidth - e.clientWidth; }"); ck('%d 해 본 것 네 가지 = %s' % (w, '모두' if w >= 900 else '한 줄에 다 들어감'), g <= 1 and (t == '따라 말하기 · 장면 담기 · 외우기 · 한마디' if w >= 820 else re.match(r'^따라 말하기( · 장면 담기)? 외 [23]가지$', t)), (t, g)); shot(p, 'w%d_many' % w); X.end(p); X.c.close(); X.hp.context.close()


def t_demo():
    with Run() as R:
        c = R.ctx(1280, 860, 'window.__lecNoTry = 0;'); p = R.page(c); p.goto(R.url + 'class-admin.html?demo=1' + Q); p.wait_for_selector('[data-act=seeOpen]'); p.wait_for_timeout(6500); p.click('[data-act=seeOpen]'); p.wait_for_timeout(300); B.pick(p); b0 = p.evaluate("() => localStorage.getItem('lec-demo-v1')")
        with c.expect_page() as pop: p.locator('.see-r:has-text("이바다")').click()
        q = pop.value; q.set_default_timeout(B.MS); er = []; q.on('pageerror', lambda e: er.append(str(e)[:200])); q.wait_for_selector('iframe'); f = inner(q); f.wait_for_selector('[data-act=s1more]'); q.wait_for_timeout(500); ck('연습 화면에서도 해 보기', band(q) == '이바다 학생 앱 | ' + SUB, band(q))
        voc(q, f); f.locator('[data-act=s1test]').first.click(); f.wait_for_selector('.sopt, #sIn', state='attached'); ck('연습 화면 = 시험이 열림', side(q)[0] == '시험 보는 중', side(q)); f = first(q); ck('연습 화면 = 처음부터', side(q)[0] == '아직 없음', side(q)); ck('연습 저장본 그대로', q.evaluate("() => localStorage.getItem('lec-demo-v1')") == b0); ck('바깥으로 나간 것 0', not [u for u in c._out if 'supabase' in u], c._out[:3]); ck('화면 오류 0', not er, er)
        f = first(q); f.locator('a[data-act=go][href^="#v="]').first.click(); ok = wait(f, "() => { const b = document.getElementById('g3Mk'); return b && !b.hidden; }", 15000); ck('연습 화면: 강의에 장면 담기 단추', ok, body(f)[:200])
        r = f.evaluate("() => window.Lec.markSet('0', decodeURIComponent(location.hash).replace(/^#v=/, '').split('&')[0], 5, true).then(x => JSON.stringify(x).slice(0, 120))")   # 시험 환경은 영상이 안 열려 단추가 쉼(앱 규칙) → 단추가 부르는 함수를 그대로 부름
        ck('장면 담기 = 옆 칸에', wait(q, "() => /장면 담기/.test(document.getElementById('pvHere').textContent)", 6000), (side(q), r)); ck('장면 담기 뒤에도 연습 저장본 그대로', q.evaluate("() => localStorage.getItem('lec-demo-v1')") == b0)
        q.goto(q.url + '&notry=1'); q.wait_for_selector('.pvb'); q.wait_for_timeout(1500); ck('?notry=1 = 지금까지의 «보기만»', band(q) == '이바다 학생 앱 | 보기만 해요 · 이 학생 기록에 남지 않아요' and not q.locator('#pvRe, #pvSide').count() and 'pvtry' not in (q.get_attribute('html', 'class') or ''), band(q))
        f = inner(q); f.wait_for_selector('[data-act=s1more]'); k0 = keys(q); voc(q, f); f.locator('[data-act=s1test]').first.click(); q.wait_for_timeout(500); ck('보기만: 시험은 안 열림 · 까닭 한 줄', not f.locator('.sopt, #sIn').count() and '보기만' in toast(f), (toast(f), body(f)[:160])); f.locator('.btn-fill').last.click(); q.wait_for_timeout(600); shot(q, 'notry'); ck('보기만: 이 기기 · 학생 자료 그대로', keys(q) == k0 and q.evaluate("() => localStorage.getItem('lec-demo-v1')") == b0 and not er, (list(keys(q)), er))


ALL = {'약속': t_pact, '어휘': t_voc, '다시': t_again, '문법': t_gram, '외우기': t_mem, '시간': t_time, '두번': t_twice, '듣기': t_lis, '녹음': t_rec, '말하기': t_say, '글': t_write, '과제': t_hw, '막기': t_block, '차례': t_line, '쓰는중': t_busy, '폭': t_size, '연습': t_demo}

if __name__ == '__main__':
    want = [a for a in sys.argv[1:] if a in ALL]
    if len(want) == 1: ALL[want[0]](); print('\n끝:', '모두 맞음' if not bad else '✕ %d' % len(bad), bad)
    else:
        fail = []
        for n in want or list(ALL):   # 하나씩 따로 켜서 돌림(서로 물들지 않게)
            r = subprocess.run([sys.executable, '-X', 'utf8', os.path.abspath(__file__), n], capture_output=True, text=True, encoding='utf-8', errors='replace'); no = [x for x in r.stdout.split('\n') if x.startswith('✕')]
            print(('○ ' if not no and r.returncode == 0 else '✕ ') + n, '· 맞음 %d' % r.stdout.count('○ '), '' if r.returncode == 0 else (r.stderr or '')[-300:], flush=True); [print('   ', x[:300]) for x in no]
            if no or r.returncode: fail.append(n)
        print('끝:', '모두 맞음' if not fail else fail); sys.exit(1 if fail else 0)
