// lec-push 시험(이 컴퓨터 안에서만 · 가짜 Deno · 가짜 fetch · 밖으로 나가는 요청 없음)
//   node lec-push.test.mjs [예전 파일] [새 파일]
//   시험용 열쇠는 돌릴 때마다 새로 만들고 파일로 남기지 않음
import { readFileSync, existsSync } from 'node:fs';
import { webcrypto as wc } from 'node:crypto';

const here = new URL('.', import.meta.url);
const OLD = process.argv[2] || new URL('../../base/fn/lec-push.ts', here);
const NEW = process.argv[3] || new URL('../lec-push.ts', here);
let nOk = 0, nBad = 0;
function ok(c, name) {
  if (c) { nOk++; } else { nBad++; console.log('틀림 · ' + name); }
}
const eq = (a, b, name) => {
  const x = JSON.stringify(a), y = JSON.stringify(b);
  ok(x === y, name + (x === y ? '' : ' · 받은 값 ' + String(x).slice(0, 300) + ' · 바란 값 ' + String(y).slice(0, 300)));
};
const b64u = (b) => Buffer.from(b).toString('base64url');
const enc = new TextEncoder();

// 함수 파일을 가짜 세상 안에서 통째로 켬(= 실행기 하나)
function boot(file, w) {
  const src = readFileSync(file, 'utf8');
  let h = null;
  const FDate = class extends Date { static now() { return w.now; } };
  const Deno = { env: { get: (n) => w.env[n] }, serve: (f) => { h = f; } };
  const AbortSig = { timeout: (ms) => { w.timeouts.push(ms); const c = new AbortController(); if (w.hang) setTimeout(() => c.abort(new Error('시간 넘김')), 5); return c.signal; } };
  const con = { log: (...a) => w.logs.push(a.join(' ')), error: (...a) => w.logs.push(a.join(' ')), warn: (...a) => w.logs.push(a.join(' ')) };
  new Function('Deno', 'fetch', 'crypto', 'Date', 'AbortSignal', 'console', src)(Deno, w.fetch, w.crypto || wc, FDate, AbortSig, con);
  return async () => JSON.parse(await (await h(new Request('http://x/', { method: 'POST' }))).text());
}

// 가짜 서버(SQL 의 lec__push_keys · claim · done 과 같은 규칙) + 가짜 푸시 서버
function world(o) {
  const w = {
    now: 1798000000000, timeouts: [], logs: [], calls: [], rpcs: [], res: [], items: [], cfg: { mode: 'on', pub: null, priv: null, jwt: {} },
    env: { SUPABASE_URL: 'http://db.test', SUPABASE_SERVICE_ROLE_KEY: 'svc' }, answer: () => [200, ''], tick: 0, hang: false, doneFail: 0,
    ...o,
  };
  w.fetch = async (url, q) => {
    url = String(url);
    if (url.startsWith('http://db.test/')) {
      const fn = url.split('/').pop(), a = JSON.parse(q.body);
      w.rpcs.push({ fn, a, h: q.headers });
      let r = {};
      if (fn === 'lec__push_keys') r = JSON.parse(JSON.stringify(w.cfg));
      else if (fn === 'lec__push_claim') { r = { ok: true, items: w.items }; w.items = []; }
      else if (fn === 'lec__push_done') {
        if (w.doneFail > 0) { w.doneFail--; return new Response('{}', { status: 500 }); }
        w.res.push(...a.p_res);
        if (a.p_jwt && typeof a.p_jwt === 'object') w.cfg.jwt = JSON.parse(JSON.stringify(a.p_jwt));
        r = { ok: true, sent: a.p_res.filter((x) => x.code >= 200 && x.code < 300).length, gone: a.p_res.filter((x) => x.code === 404 || x.code === 410).length };
      }
      return new Response(JSON.stringify(r), { status: 200 });
    }
    const body = Buffer.from(q.body);
    const c = { url, method: q.method, headers: { ...q.headers }, body: body.toString('hex'), text: body.toString('utf8'), len: body.length };
    w.calls.push(c);
    w.now += w.tick;
    if (w.hang) return await new Promise((_, no) => q.signal.addEventListener('abort', () => no(q.signal.reason)));
    const [s, t] = w.answer(c, w.calls.length - 1);
    if (s === 'net') throw new TypeError('connection reset');
    return new Response(t || null, { status: s });
  };
  return w;
}

const id = (n) => '1111111' + n + '-2222-4333-8444-55555555555' + n;
const kidMark = '00000000-0009-abcd-ef01-234567890abc';
const tok = (n) => String(n).padStart(2, '0').repeat(32);
const PROD = 'https://api.push.apple.com/3/device/', DEV = 'https://api.sandbox.push.apple.com/3/device/';

async function vapid() {
  const kp = await wc.subtle.generateKey({ name: 'ECDSA', namedCurve: 'P-256' }, true, ['sign', 'verify']);
  return { pub: b64u(await wc.subtle.exportKey('raw', kp.publicKey)), priv: (await wc.subtle.exportKey('jwk', kp.privateKey)).d };
}
async function appleKey() {
  const kp = await wc.subtle.generateKey({ name: 'ECDSA', namedCurve: 'P-256' }, true, ['sign', 'verify']);
  const b = Buffer.from(await wc.subtle.exportKey('pkcs8', kp.privateKey)).toString('base64');
  return { pub: kp.publicKey, b, pem: '-----BEGIN PRIVATE KEY-----\n' + b.match(/.{1,64}/g).join('\n') + '\n-----END PRIVATE KEY-----\n' };
}
const V = await vapid();
const ua = await wc.subtle.generateKey({ name: 'ECDH', namedCurve: 'P-256' }, true, ['deriveBits']);
const uaPub = b64u(await wc.subtle.exportKey('raw', ua.publicKey)), uaAuth = b64u(wc.getRandomValues(new Uint8Array(16)));
const item = (sub, endpoint, x) => ({ sub, endpoint, p256dh: uaPub, auth: uaAuth, t: '올림포스 3강', b: '새 수업 영상이 올라왔어요', ids: [id(1)], ...x });
const K = await appleKey();
const SEC = { APNS_KEY: K.pem, APNS_KID: 'ABCDE12345', APNS_TEAM: 'TEAM567890' };
const W = (o = {}) => { const w = world(o); w.cfg.pub = V.pub; w.cfg.priv = V.priv; if (!o.nosec) Object.assign(w.env, SEC); return w; };
const bearer = (c) => c.headers.authorization.replace(/^bearer /, '');

// 1. 예전 함수와 새 함수: 다른 폰으로 가는 요청과 서버 부름이 바이트까지 같은가
if (existsSync(OLD)) {
  const fixed = await wc.subtle.generateKey({ name: 'ECDH', namedCurve: 'P-256' }, true, ['deriveBits']);
  const subtle = new Proxy(wc.subtle, { get(t, p) {
    if (p === 'generateKey') return async (a, ...r) => (a.name === 'ECDH' ? fixed : t.generateKey(a, ...r));
    if (p === 'sign') return async (a, k, d) => (a.name === 'ECDSA' ? Buffer.concat([Buffer.from(await t.digest('SHA-256', d)), Buffer.alloc(32, 7)]) : t.sign(a, k, d));
    return t[p].bind(t);
  } });
  const crypto = { subtle, getRandomValues: (a) => a.fill(9) };
  const eps = ['https://fcm.googleapis.com/fcm/send/abc:def', 'https://web.push.apple.com/QOabc', 'https://updates.push.services.mozilla.com/wpush/v2/gAAA',
    'https://wns2-pn1p.notify.windows.com/w/?token=x', 'https://android.googleapis.com/gcm/send/x', 'https://evil.example.com/x'];
  // 한 묶음 여섯 폰은 함께 나가 누가 먼저인지는 예전 함수도 그때그때 다름 → 줄만 세워 견줌(내용은 바이트까지)
  const sortKeys = (o) => (o && typeof o === 'object' && !Array.isArray(o) ? Object.fromEntries(Object.keys(o).sort().map((k) => [k, sortKeys(o[k])])) : o);
  const line = (a) => a.map((x) => JSON.stringify(x)).sort();
  const mk = () => {
    const a = [];
    for (let i = 0; i < 14; i++) a.push(item(i + 1, eps[i % eps.length], [{}, { ids: [id(1), kidMark] }, { t: '', b: '' }, { ids: [] }, { t: '가'.repeat(1200) }, { ids: [id(1), id(2), id(3)] }][(i * 5 + 1) % 6]));
    a.push(item(90, eps[0], { p256dh: 'AAAA' }), item(-5, eps[0], {}));
    return a;
  };
  for (const [name, ans] of [['성공', () => [201, '']], ['섞인 답', (c) => [[201, 410, 404, 429, 500, 403, 400, 'net'][(c.len + c.url.length) % 8], '{"reason":"BadDeviceToken"}']]]) {
    for (const sec of [false, true]) {
      const run = async (f) => { const w = W({ nosec: !sec, crypto, items: mk(), answer: ans }); w.cfg.pub = V.pub; const r = await boot(f, w)(); return { r, calls: line(w.calls), codes: w.res.map((x) => x.code), rpcs: w.rpcs.map((x) => ({ ...x, a: { ...x.a, p_jwt: sortKeys(x.a.p_jwt) } })), tm: w.timeouts, logs: w.logs }; };
      const a = await run(OLD), b = await run(NEW);
      ok(a.calls.length >= 10, '견줌 · 보낸 요청이 있음 ' + a.calls.length);
      if (name === '섞인 답') ok(new Set(a.codes).size >= 4, '견줌 · 여러 번호가 섞임 ' + a.codes);
      eq(b.calls, a.calls, '견줌 · 푸시 요청(' + name + ' · 비밀 값 ' + sec + ')');
      eq(b.rpcs, a.rpcs, '견줌 · 서버 부름(' + name + ')');
      eq(b.r, a.r, '견줌 · 대답(' + name + ')');
      eq(b.tm, a.tm, '견줌 · 시간 상한(' + name + ')');
    }
  }
  // 애플 앱 주소가 섞여 있어도 나머지 폰의 요청은 같음
  const run = async (f, extra) => { const w = W({ crypto, items: mk().concat(extra), answer: () => [201, ''] }); await boot(f, w)(); return line(w.calls.filter((c) => !c.url.startsWith('https://api.'))); };
  eq(await run(NEW, [item(70, PROD + tok(1)), item(71, DEV + tok(2))]), await run(OLD, []), '견줌 · 애플 앱 주소가 섞인 묶음');
  // 열쇠가 아직 없음 · 꺼짐
  for (const cfg of [{ mode: 'off' }]) {
    const f = async (p) => { const w = world({ cfg: { ...cfg } }); const r = await boot(p, w)(); return [r, w.rpcs, w.calls]; };
    eq(await f(NEW), await f(OLD), '견줌 · 꺼짐');
  }
} else console.log('예전 파일이 없어 견줌은 건너뜀');

// 2. 보내는 글과 머리글 · 토큰 서명
{
  const w = W({ items: [item(1, PROD + tok(1)), item(2, DEV + tok(2), { ids: [id(1), id(2), kidMark] })] });
  const r = await boot(NEW, w)();
  eq([r.ok, r.sent, r.gone, 'apns' in r], [true, 2, 0, false], '보냄 · 대답');
  const c = w.calls[0], d = w.calls[1];
  eq([c.url, d.url, c.method], [PROD + tok(1), DEV + tok(2), 'POST'], '보냄 · 주소');
  eq(Object.keys(c.headers).sort(), ['apns-collapse-id', 'apns-expiration', 'apns-priority', 'apns-push-type', 'apns-topic', 'authorization'], '보냄 · 머리글 이름');
  eq([c.headers['apns-topic'], c.headers['apns-push-type'], c.headers['apns-priority'], c.headers['apns-expiration']],
    ['io.github.goodmannerboy.hisclass', 'alert', '10', String(1798000000 + 86400)], '보냄 · 머리글 값');
  eq(JSON.parse(c.text), { aps: { alert: { title: '올림포스 3강', body: '새 수업 영상이 올라왔어요' }, sound: 'default' }, ids: [id(1)] }, '보냄 · 글');
  eq(c.headers['apns-collapse-id'], 'lec-' + id(1), '꼬리표 · 하나');
  eq(d.headers['apns-collapse-id'], 'lec-' + id(1) + '-abcdef01', '꼬리표 · 형제 표식');
  ok(Buffer.byteLength(d.headers['apns-collapse-id']) <= 64, '꼬리표 · 64바이트 안');
  eq(JSON.parse(d.text).ids, [id(1), id(2), kidMark], '보냄 · ids 여럿');
  const [h, p, s] = bearer(c).split('.');
  eq(JSON.parse(Buffer.from(h, 'base64url')), { alg: 'ES256', kid: 'ABCDE12345' }, '토큰 · 머리');
  eq(JSON.parse(Buffer.from(p, 'base64url')), { iss: 'TEAM567890', iat: 1798000000 }, '토큰 · 몸');
  ok(await wc.subtle.verify({ name: 'ECDSA', hash: 'SHA-256' }, K.pub, Buffer.from(s, 'base64url'), enc.encode(h + '.' + p)), '토큰 · 서명');
  eq(Buffer.from(s, 'base64url').length, 64, '토큰 · 서명 길이');
  eq(w.logs, [], '기록에 아무것도 찍지 않음');
  ok(!JSON.stringify(r).includes(bearer(c)) && !JSON.stringify(w.cfg.jwt).includes(K.b.slice(20, 60)), '대답 · 적어 둔 칸에 열쇠 없음');
}
// 일꾼(class-sw.js)의 꼬리표 · 기본 제목 · 자르는 길이와 같은가
{
  const swf = new URL('../../base/site/class-sw.js', here);
  if (existsSync(swf)) {
    const shown = [], L = {};
    new Function('self', readFileSync(swf, 'utf8'))({ addEventListener: (n, f) => { L[n] = f; }, registration: { showNotification: (t, o) => { shown.push([t, o.body, o.tag, o.data.ids]); } }, clients: {} });
    const cases = [{}, { t: '', b: '' }, { ids: [] }, { ids: [id(1), id(2)] }, { ids: [id(1), kidMark] }, { ids: ['나쁨', id(3)] }, { t: '가'.repeat(300), b: '나'.repeat(900) },
      { ids: [1, 2, 3, 4, 5, 6, 7, 8, 9, 1, 2, 3].map(id) }, { t: undefined, b: null }];
    const w = W({ items: cases.map((x, i) => item(i + 1, PROD + tok(i), x)) });
    await boot(NEW, w)();
    cases.forEach((x, i) => {
      const it = item(1, '', x);
      L.push({ data: { json: () => ({ t: String(it.t || ''), b: String(it.b || ''), ids: it.ids }) }, waitUntil: () => {} });
      const j = JSON.parse(w.calls[i].text);
      eq([j.aps.alert.title, j.aps.alert.body, w.calls[i].headers['apns-collapse-id'], j.ids], shown[i], '일꾼과 같음 ' + i);
    });
  }
}
// 3. 바이트 상한 · 반쪽 글자
{
  const ten = [1, 2, 3, 4, 5, 6, 7, 8, 9].map(id).concat(kidMark);
  const w = W({ items: [item(1, PROD + tok(1), { t: '가'.repeat(5000), b: '힣'.repeat(5000), ids: ten }), item(2, PROD + tok(2), { t: '\u0001'.repeat(500), b: '\u0001'.repeat(500), ids: ten }),
    item(3, PROD + tok(3), { t: '가'.repeat(79) + '😀', b: '나'.repeat(199) + '😀' })] });
  const r = await boot(NEW, w)();
  eq(r.sent, 3, '긴 글도 보냄');
  ok(w.calls.every((c) => c.len <= 4096), '4,096바이트 안 ' + w.calls.map((c) => c.len));
  const a = JSON.parse(w.calls[2].text).aps.alert;
  eq([a.title, a.body], ['가'.repeat(79), '나'.repeat(199)], '반쪽 그림 글자는 뺌');
  ok(!/\\ud[89a-f]/i.test(w.calls[2].text), '글에 반쪽 글자 표기 없음');
}
// 4. 토큰 다시 쓰기: 여러 묶음에서 한 번 · 50분 안은 그대로 · 넘기면 새로 · 새 실행기(기억 없음)도 서버 칸에서
{
  const many = () => Array.from({ length: 15 }, (_, i) => item(i + 1, PROD + tok(i)));
  const w = W({ items: many() });
  await boot(NEW, w)();
  eq([w.calls.length, new Set(w.calls.map(bearer)).size], [15, 1], '세 묶음에서 토큰 하나');
  eq(w.rpcs.filter((x) => x.fn === 'lec__push_done').map((x) => !!x.a.p_jwt), [true, false, false], '토큰은 처음 한 번만 적음');
  eq(Object.keys(w.cfg.jwt.apns).sort(), ['iat', 'k', 't'], '적어 둔 칸의 꼴');
  const t1 = bearer(w.calls[0]);
  const again = async (ms, f) => { w.now += ms; w.items = [item(1, PROD + tok(1))]; w.calls.length = 0; w.rpcs.length = 0; await (f || boot(NEW, w))(); return bearer(w.calls[0]); };
  eq(await again(49 * 60000) === t1, true, '49분 뒤 = 같은 토큰');
  eq(w.rpcs.at(-1).a.p_jwt, null, '49분 뒤 = 다시 적지 않음');
  const t2 = await again(60000);
  ok(t2 !== t1, '50분 = 새 토큰');
  eq(JSON.parse(Buffer.from(t2.split('.')[1], 'base64url')).iat, Math.floor(w.now / 1000), '새 토큰의 iat');
  // 다른 실행이 칸을 옛 값으로 덮어도 같은 실행기면 그 토큰을 도로 적음
  const h = boot(NEW, w);
  const t3 = await again(51 * 60000, h);
  w.cfg.jwt = {};
  eq(await again(60000, h) === t3 && w.cfg.jwt.apns.t === t3, true, '칸이 지워져도 다시 만들지 않고 도로 적음');
  // 비밀 값을 바꾸면 바로 새 토큰
  const K2 = await appleKey();
  w.env.APNS_KEY = K2.pem;
  const t4 = await again(60000, h);
  const [a, b, s] = t4.split('.');
  ok(await wc.subtle.verify({ name: 'ECDSA', hash: 'SHA-256' }, K2.pub, Buffer.from(s, 'base64url'), enc.encode(a + '.' + b)), '열쇠를 바꾸면 바로 새 열쇠로');
  w.cfg.jwt.apns.iat += 7200;
  ok((await again(1000)) !== t4, '앞날로 적힌 토큰은 쓰지 않음');
  // 알림 열쇠(VAPID) 토큰과 함께 있음
  w.items = [item(1, PROD + tok(1)), item(2, 'https://fcm.googleapis.com/fcm/send/x')];
  await boot(NEW, w)();
  eq(Object.keys(w.cfg.jwt).sort(), ['apns', 'https://fcm.googleapis.com'], '한 칸에 함께');
}
// 5. 비밀 값: 없음 · 하나만 빠짐 · 깨짐 · 여러 꼴의 p8 · 주제 바꿈
{
  const go = async (e) => { const w = W({ nosec: true, items: [item(1, PROD + tok(1)), item(2, 'https://fcm.googleapis.com/fcm/send/x'), item(3, DEV + tok(3))], answer: (c) => [c.url.includes('fcm') ? 201 : 200, ''] }); Object.assign(w.env, e); const r = await boot(NEW, w)(); return { w, r, codes: w.res.map((x) => x.code) }; };
  for (const [n, e] of [['모두 없음', {}], ['번호 없음', { ...SEC, APNS_KID: '' }], ['팀 없음', { ...SEC, APNS_TEAM: undefined }], ['빈칸뿐', { ...SEC, APNS_TEAM: '  ' }]]) {
    const x = await go(e);
    eq([x.codes, x.w.calls.length, x.r.ok, x.r.apns, 'apns' in x.w.cfg.jwt], [[0, 201, 0], 1, true, { NoSecret: 2 }, false], '비밀 값 ' + n);
  }
  const bad = await go({ ...SEC, APNS_KEY: '-----BEGIN PRIVATE KEY-----\nabcd\n-----END PRIVATE KEY-----' });
  eq([bad.codes, bad.r.apns], [[0, 201, 0], { BadKey: 2 }], '깨진 열쇠');
  const forms = { '\\n 글자': K.pem.replace(/\n/g, '\\n'), '\\r\\n 글자': K.pem.replace(/\n/g, '\\r\\n'), CRLF: K.pem.replace(/\n/g, '\r\n'), '한 줄(빈칸)': K.pem.replace(/\n/g, ' '), '몸만': K.b, 따옴표: '"' + K.pem.replace(/\n/g, '\\n') + '"' };
  for (const n in forms) {
    const x = await go({ ...SEC, APNS_KEY: forms[n], APNS_KID: ' ABCDE12345\n' });
    const [h, p, s] = bearer(x.w.calls.find((c) => c.url.startsWith(PROD))).split('.');
    ok(x.codes.join() === '200,201,200' && JSON.parse(Buffer.from(h, 'base64url')).kid === 'ABCDE12345'
      && await wc.subtle.verify({ name: 'ECDSA', hash: 'SHA-256' }, K.pub, Buffer.from(s, 'base64url'), enc.encode(h + '.' + p)), 'p8 꼴 · ' + n);
  }
  const tp = await go({ ...SEC, APNS_TOPIC: 'com.example.app' });
  eq(tp.w.calls.find((c) => c.url.startsWith(PROD)).headers['apns-topic'], 'com.example.app', '주제 바꿈');
}
// 6. 애플의 답 번호
{
  const one = async (s, reason, o) => { const w = W({ items: [item(1, PROD + tok(1))], answer: () => [s, reason ? JSON.stringify({ reason }) : ''], ...o }); const r = await boot(NEW, w)(); return { code: w.res[0].code, n: w.calls.length, r, w }; };
  const T = [[200, '', 200], [410, 'Unregistered', 410], [410, 'ExpiredToken', 410], [400, 'BadDeviceToken', 410], [400, 'DeviceTokenNotForTopic', 400], [400, 'TopicDisallowed', 400], [400, 'BadTopic', 400],
    [403, 'InvalidProviderToken', 403], [403, 'BadEnvironmentKeyIdInToken', 403], [403, 'Forbidden', 403], [404, 'BadPath', 400], [405, 'MethodNotAllowed', 405], [413, 'PayloadTooLarge', 413],
    [429, 'TooManyRequests', 429], [429, 'TooManyProviderTokenUpdates', 429], [500, 'InternalServerError', 500], [503, 'ServiceUnavailable', 503], [503, 'Shutdown', 503], [400, '', 400]];
  for (const [s, why, code] of T) {
    const x = await one(s, why);
    eq([x.code, x.n, x.r.ok, x.r.apns], [code, 1, true, s === 200 ? undefined : { [why || 'Http' + s]: 1 }], '번호 ' + s + ' ' + why);
  }
  eq((await one(502, '', { answer: () => [502, '<html>'] })).code, 502, '글이 JSON 이 아님');
  const net = await one('net');
  eq([net.code, net.n, net.r.apns], [0, 1, { Network: 1 }], '네트워크 끊김');
  const hang = await one(200, '', { hang: true });
  eq([hang.code, hang.r.apns], [0, { Network: 1 }], '시간 넘김');
  const w = W({ items: ['https://api.push.apple.com/3/device/xyz', 'https://api.push.apple.com/', PROD + tok(1) + '/../x', PROD + 'abc'].map((e, i) => item(i + 1, e)) });
  await boot(NEW, w)();
  eq([w.res.map((x) => x.code), w.calls.length], [[400, 0, 400, 400], 0], '꼴이 깨진 애플 주소는 부르지 않고 지우지도 않음');
}
// 7. ExpiredProviderToken: 여섯 폰이 함께 거절돼도 새 토큰 하나 · 폰마다 한 번만 다시 · 계속 거절이면 403
{
  const items = () => Array.from({ length: 8 }, (_, i) => item(i + 1, PROD + tok(i)));
  const w = W({ items: [item(1, PROD + tok(1))] });
  await boot(NEW, w)();
  const old = bearer(w.calls[0]);
  w.now += 60000; w.calls.length = 0; w.res.length = 0; w.items = items();
  w.answer = (c) => (bearer(c) === old ? [403, '{"reason":"ExpiredProviderToken"}'] : [200, '']);
  const r = await boot(NEW, w)();
  eq([w.res.map((x) => x.code), w.calls.length, new Set(w.calls.map(bearer)).size, 'apns' in r], [Array(8).fill(200), 14, 2, false], '낡은 토큰 → 새 토큰 하나로 다시');
  ok(w.cfg.jwt.apns.t !== old && w.cfg.jwt.apns.t === bearer(w.calls.at(-1)), '새 토큰을 적음');
  const x = W({ items: items(), answer: () => [403, '{"reason":"ExpiredProviderToken"}'] });
  const rx = await boot(NEW, x)();
  eq([x.res.map((y) => y.code), x.calls.length, new Set(x.calls.map(bearer)).size, rx.apns], [Array(8).fill(403), 14, 2, { ExpiredProviderToken: 8 }], '계속 거절 = 403 · 토큰은 모두 둘까지만');
}
// 8. 시간: 전체 25초 · 남은 폰은 0 · 한 번 상한은 10초와 남은 시간 가운데 작은 것
{
  const w = W({ items: Array.from({ length: 30 }, (_, i) => item(i + 1, PROD + tok(i))), tick: 1500 });
  const r = await boot(NEW, w)();
  eq([w.calls.length, r.late, r.sent, w.res.length, w.res.filter((x) => x.code === 0).length], [18, 12, 18, 30, 12], '시간이 다 되면 남은 폰은 0');
  ok(w.timeouts.every((m) => m >= 1 && m <= 10000), '시간 상한 10초 안');
}
// 9. 적기가 한 번 실패해도 토큰과 결과는 다음 묶음 때 함께
{
  const w = W({ items: Array.from({ length: 8 }, (_, i) => item(i + 1, PROD + tok(i))), doneFail: 1 });
  const r = await boot(NEW, w)();
  eq([r.ok, w.res.length, !!w.cfg.jwt.apns, new Set(w.calls.map(bearer)).size], [true, 8, true, 1], '적기 실패 뒤 다시');
}
console.log('맞음 ' + nOk + ' · 틀림 ' + nBad);
process.exit(nBad ? 1 : 0);
