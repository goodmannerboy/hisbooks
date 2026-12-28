// @ts-nocheck
// 히즈 클래스 · 새 영상 알림 보내기(lec-push · 11-17 · CLAUDE.md §8-205)
//   매분 점검(pg_cron «his-lec-push» → lec_push_tick)이 보낼 것이 있을 때만 이 함수를 부릅니다(열쇠 없이).
//   이 함수는 받은 글을 읽지 않고, 서버 열쇠로 lec__push_claim 을 불러 지금 보낼 것만 받아 보낸 뒤 lec__push_done 에 결과를 적습니다.
// 배포(대시보드): Edge Functions › Deploy a new function › Via Editor › 이름 lec-push › 이 파일을 통째로 붙여 넣고 Deploy
//   › 그 함수의 Details(설정)에서 «Verify JWT with legacy secret»(Enforce JWT) 를 끕니다(매분 점검이 열쇠 없이 부르므로 · 끄지 않으면 401).
//   비밀 값(Secrets)은 새로 넣을 것이 없습니다(SUPABASE_URL · 서버 열쇠는 Supabase 가 스스로 넣어 줌).
//   아이폰 앱(12-28)에 보낼 때만: APNS_KEY(p8 글) · APNS_KID(열쇠 번호 10자) · APNS_TEAM(팀 번호 10자) · 선택 APNS_TOPIC. 없으면 아이폰 앱만 0(못 보냄) · 다른 폰은 그대로.
// 알림 열쇠(VAPID): 처음 돌 때 스스로 만들어 lec_push_cfg 에 넣습니다(먼저 넣은 것이 이김 · 어디에도 따로 적지 않음).
// 표준: RFC 8291(aes128gcm · 기록 크기 4096 · keyid = 보내는 쪽 임시 공개 열쇠 65바이트) · RFC 8292(VAPID ES256) · RFC 8030(TTL · Urgency · Topic)
// 아무것도 import 하지 않습니다(WebCrypto · fetch 만).

const SUB = 'https://goodmannerboy.github.io/hisbooks/';
const HOSTS = /^https:\/\/(fcm\.googleapis\.com|android\.googleapis\.com|[a-z0-9-]+(\.[a-z0-9-]+)*\.push\.apple\.com|updates\.push\.services\.mozilla\.com|[a-z0-9-]+(\.[a-z0-9-]+)*\.notify\.windows\.com)\/[^\s]+$/;
const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/;
const RS = 4096;
const BATCH = 6;
// 시간 상한: fetch 한 번(푸시 서버 · DB) = 10초 · 보내기 전체 = 25초(매분 점검 pg_net 이 30초 기다림 · 함수 시간 한도 150초보다 훨씬 안쪽)
//   푸시 fetch 가 끊기면 그 폰은 0 · 25초가 지나면 남은 폰은 보내지 않고 0 으로 적음(많아야 한 번 · 다시 보내지 않음)
const LIM = { fetch: 10000, send: 25000 };
const te = new TextEncoder();

function b64u(buf) {
  const b = buf instanceof Uint8Array ? buf : new Uint8Array(buf);
  let s = '';
  for (let i = 0; i < b.length; i++) s += String.fromCharCode(b[i]);
  return btoa(s).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
}

function unb64u(s) {
  let t = String(s || '').replace(/-/g, '+').replace(/_/g, '/');
  while (t.length % 4) t += '=';
  const bin = atob(t);
  const o = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) o[i] = bin.charCodeAt(i);
  return o;
}

function cat() {
  let n = 0;
  for (let i = 0; i < arguments.length; i++) n += arguments[i].length;
  const o = new Uint8Array(n);
  let p = 0;
  for (let i = 0; i < arguments.length; i++) {
    o.set(arguments[i], p);
    p += arguments[i].length;
  }
  return o;
}

async function hmac(key, data) {
  const k = await crypto.subtle.importKey('raw', key, { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
  return new Uint8Array(await crypto.subtle.sign('HMAC', k, data));
}

// RFC 8291 §3.4 · RFC 8188: 받는 폰의 공개 열쇠(p256dh) · auth 로 한 기록짜리 aes128gcm 본문
//   opt = { salt, keyPair } 는 표준 시험 값을 맞출 때만(보통은 매번 새로 만듦)
async function encrypt(plain, uaPubB64, authB64, opt) {
  const uaPub = unb64u(uaPubB64);
  const auth = unb64u(authB64);
  if (uaPub.length !== 65 || uaPub[0] !== 4 || auth.length !== 16) throw new Error('key');
  if (plain.length + 1 + 16 > RS) throw new Error('size');
  const salt = (opt && opt.salt) || crypto.getRandomValues(new Uint8Array(16));
  const kp = (opt && opt.keyPair) || (await crypto.subtle.generateKey({ name: 'ECDH', namedCurve: 'P-256' }, true, ['deriveBits']));
  const asPub = new Uint8Array(await crypto.subtle.exportKey('raw', kp.publicKey));
  const uaKey = await crypto.subtle.importKey('raw', uaPub, { name: 'ECDH', namedCurve: 'P-256' }, false, []);
  const ecdh = new Uint8Array(await crypto.subtle.deriveBits({ name: 'ECDH', public: uaKey }, kp.privateKey, 256));
  const prkKey = await hmac(auth, ecdh);
  const ikm = await hmac(prkKey, cat(te.encode('WebPush: info\0'), uaPub, asPub, new Uint8Array([1])));
  const prk = await hmac(salt, ikm);
  const cek = (await hmac(prk, cat(te.encode('Content-Encoding: aes128gcm\0'), new Uint8Array([1])))).slice(0, 16);
  const nonce = (await hmac(prk, cat(te.encode('Content-Encoding: nonce\0'), new Uint8Array([1])))).slice(0, 12);
  const key = await crypto.subtle.importKey('raw', cek, { name: 'AES-GCM' }, false, ['encrypt']);
  const ct = new Uint8Array(await crypto.subtle.encrypt({ name: 'AES-GCM', iv: nonce, tagLength: 128 }, key, cat(plain, new Uint8Array([2]))));
  const head = new Uint8Array(21 + asPub.length);
  head.set(salt, 0);
  new DataView(head.buffer).setUint32(16, RS);
  head[20] = asPub.length;
  head.set(asPub, 21);
  return cat(head, ct);
}

// RFC 8292: aud = 푸시 주소의 origin · exp = 12시간 · sub = 앱 주소
async function vapidJwt(aud, pubB64, privB64, nowMs) {
  const pub = unb64u(pubB64);
  const jwk = { kty: 'EC', crv: 'P-256', x: b64u(pub.slice(1, 33)), y: b64u(pub.slice(33, 65)), d: privB64, ext: true };
  const key = await crypto.subtle.importKey('jwk', jwk, { name: 'ECDSA', namedCurve: 'P-256' }, false, ['sign']);
  const exp = Math.floor(nowMs / 1000) + 12 * 3600;
  const h = b64u(te.encode(JSON.stringify({ typ: 'JWT', alg: 'ES256' })));
  const p = b64u(te.encode(JSON.stringify({ aud: aud, exp: exp, sub: SUB })));
  const sig = new Uint8Array(await crypto.subtle.sign({ name: 'ECDSA', hash: 'SHA-256' }, key, te.encode(h + '.' + p)));
  return { t: h + '.' + p + '.' + b64u(sig), exp: exp };
}

// 알림 열쇠 한 쌍(P-256): 공개 = raw 65바이트(87자) · 비밀 = d 32바이트(43자)
async function makeKeys() {
  const kp = await crypto.subtle.generateKey({ name: 'ECDSA', namedCurve: 'P-256' }, true, ['sign', 'verify']);
  const pub = new Uint8Array(await crypto.subtle.exportKey('raw', kp.publicKey));
  const jwk = await crypto.subtle.exportKey('jwk', kp.privateKey);
  return { pub: b64u(pub), priv: jwk.d };
}

function env(n) {
  return (typeof Deno !== 'undefined' && Deno.env.get(n)) || '';
}

// 서버 열쇠: 새 열쇠(SUPABASE_SECRET_KEYS 의 default) → 예전 서버 열쇠 · 값은 어디에도 적지 않음
function dbKey() {
  try {
    const j = JSON.parse(env('SUPABASE_SECRET_KEYS') || '{}');
    if (j && typeof j.default === 'string' && j.default) return j.default;
  } catch (e) {}
  return env('SB_SERVICE_KEY') || env('SUPABASE_SERVICE_ROLE_KEY');
}

// PostgREST RPC 만 씀(오류 글에는 함수 이름과 상태 번호만)
async function rpc(fn, args) {
  const key = dbKey();
  const h = { 'Content-Type': 'application/json', apikey: key };
  if (!/^sb_/.test(key)) h.Authorization = 'Bearer ' + key;
  const r = await fetch(env('SUPABASE_URL') + '/rest/v1/rpc/' + fn, {
    method: 'POST', headers: h, body: JSON.stringify(args || {}), signal: AbortSignal.timeout(LIM.fetch),
  });
  if (!r.ok) {
    try { await r.arrayBuffer(); } catch (e) {}
    throw new Error(fn + ' ' + r.status);
  }
  return await r.json();
}

// Topic(RFC 8030 · URL-safe base64 글자 · 32자 이하): 첫 id 의 글자 32자 = 예전 그대로
//   FIX421(12-14 · §8-276): 형제 폰 = ids 둘째 칸부터 자녀 표식('00000000-0009-' · lec__push_kid)이 있으면 첫 id 앞 24자 + 표식 8자
//   (첫 강의가 같은 형제 알림이 꺼진 폰의 푸시 서버에서 서로 갈아 끼워지지 않게 · 표식이 없으면 바이트 같음)
function lecTopic(ids) {
  const t = String(ids[0] || 'new').replace(/[^A-Za-z0-9_]/g, '').slice(0, 32);
  for (let i = 1; i < ids.length; i++) {
    const m = String(ids[i]);
    if (/^00000000-0009-/.test(m)) return t.slice(0, 24) + m.slice(14).replace(/[^A-Za-z0-9_]/g, '').slice(0, 8);
  }
  return t;
}

// ── 아이폰 앱(애플 APNs 에 바로 · 12-28) ──
// 구독 주소 = https://api.push.apple.com/3/device/<토큰>(개발 판은 api.sandbox) · 사파리 웹 푸시(web.push.apple.com)는 아래 예전 길 그대로
// 애플 문서: sending-notification-requests-to-apns · establishing-a-token-based-connection-to-apns · handling-notification-responses-from-apns
const APNS = /^https:\/\/api\.(sandbox\.)?push\.apple\.com\//;
const APNS_EP = /^https:\/\/api\.(sandbox\.)?push\.apple\.com\/3\/device\/([0-9a-fA-F]{2}){16,200}$/;
const APNS_USE = 50 * 60;   // 애플 토큰을 다시 쓰는 시간(초) · 애플 규칙 = 20분보다 자주 새로 만들지 말 것 · 60분을 넘기면 거절
const APNS_MAX = 4096;
const LEC_T = '새 수업 영상이 올라왔어요';   // class-sw.js 의 기본 제목과 같음
let apnsMem = null;   // 이 실행기가 마지막으로 쓴 토큰(다른 실행이 jwt 칸을 옛 값으로 덮어도 20분 안에 또 만들지 않게)

// 한 번 부를 때의 애플 쪽 상태: p = 토큰 약속(여섯 폰이 함께 씀) · renewed = 다시 만들었나 · why = 못 보낸 까닭과 개수(대답에만)
function apnsRun(jwt, changed) {
  return { jwt: jwt, changed: changed, p: null, renewed: false, why: {} };
}

function apnsWhy(run, s) {
  const w = String(s || '').replace(/[^A-Za-z0-9]/g, '').slice(0, 40) || 'unknown';
  run.why[w] = (run.why[w] || 0) + 1;
}

// 애플 토큰(ES256): 머리 {alg, kid} · 몸 {iss, iat} · jwt 칸의 'apns' 에 {t, iat, k} 로 넣어 50분 다시 씀
//   k = 번호 + 열쇠 지문(SHA-256 앞 16자) → 비밀 값을 바꾸면 50분을 기다리지 않고 바로 새로 만듦
async function apnsToken(run, fresh) {
  const pem = env('APNS_KEY'), kid = env('APNS_KID').trim(), team = env('APNS_TEAM').trim();
  if (!pem || !kid || !team) throw new Error('NoSecret');
  // 줄바꿈이 진짜 줄바꿈이든 \n 글자든 · 머리글 줄이 있든 없든 받음
  const b = pem.replace(/\\[rn]/g, '\n').replace(/-----[^-]*-----/g, '').replace(/[^A-Za-z0-9+\/]/g, '');
  const fp = b64u(await crypto.subtle.digest('SHA-256', te.encode(b))).slice(0, 16);
  const k = team + '.' + kid + '.' + fp;
  const now = Math.floor(Date.now() / 1000);
  if (!fresh) {
    const ok = function (c) {
      return c && c.k === k && typeof c.t === 'string' && typeof c.iat === 'number' && now - c.iat < APNS_USE && c.iat - now < 60;
    };
    if (ok(run.jwt.apns)) {
      apnsMem = run.jwt.apns;
      return run.jwt.apns.t;
    }
    if (ok(apnsMem)) {
      run.jwt.apns = apnsMem;
      run.changed();
      return apnsMem.t;
    }
  }
  let key;
  try {
    key = await crypto.subtle.importKey('pkcs8', unb64u(b), { name: 'ECDSA', namedCurve: 'P-256' }, false, ['sign']);
  } catch (e) {
    throw new Error('BadKey');
  }
  const h = b64u(te.encode(JSON.stringify({ alg: 'ES256', kid: kid })));
  const p = b64u(te.encode(JSON.stringify({ iss: team, iat: now })));
  const sig = await crypto.subtle.sign({ name: 'ECDSA', hash: 'SHA-256' }, key, te.encode(h + '.' + p));
  apnsMem = run.jwt.apns = { t: h + '.' + p + '.' + b64u(sig), iat: now, k: k };
  run.changed();
  return apnsMem.t;
}

// 알림 꼬리표: class-sw.js 의 lecTag 와 같은 규칙(가장 길 때 49바이트 · 애플 상한 64)
function lecTag(ids) {
  const t = 'lec-' + (ids[0] || 'new');
  for (let i = 1; i < ids.length; i++) {
    if (/^00000000-0009-/.test(ids[i])) return t + '-' + ids[i].slice(14).replace(/-/g, '').slice(0, 8);
  }
  return t;
}

// 앞 n 자(class-sw.js 와 같은 길이) · 그림 글자가 반으로 잘리면 그 반쪽은 뺌
function cut(s, n) {
  return s.slice(0, n).replace(/[\uD800-\uDBFF]$/, '');
}

function apnsBody(it, ids) {
  const t = (typeof it.t === 'string' && cut(it.t, 80)) || LEC_T;
  const b = typeof it.b === 'string' ? cut(it.b, 200) : '';
  return te.encode(JSON.stringify({ aps: { alert: { title: t, body: b }, sound: 'default' }, ids: ids }));
}

// 애플의 답 → lec__push_done · lec__tp_done 에 넘기는 번호(404 · 410 = 그 폰 지움 · 0 · 429 · 5xx = 선생님 폰만 다시 · 그 밖 = 끝)
//   BadDeviceToken → 410: 죽은 주소라 지움(앱을 열면 새 주소가 저절로 저장됨)
//   404(BadPath) → 400: 애플의 404 는 «없는 폰»이 아니라 «잘못 부름»이라 폰을 지우면 안 됨
//   DeviceTokenNotForTopic(400) · 403 은 그대로: 비밀 값을 잘못 넣은 때 모든 폰이 지워지지 않게
function apnsCode(status, reason) {
  if (status === 400 && reason === 'BadDeviceToken') return 410;
  if (status === 404) return 400;
  return status;
}

async function sendApns(ep, it, ids, run, ms) {
  try {
    if (!APNS_EP.test(ep)) {
      apnsWhy(run, 'BadEndpoint');
      return 400;
    }
    const body = apnsBody(it, ids);
    if (body.length > APNS_MAX) {
      apnsWhy(run, 'TooLarge');
      return 0;
    }
    const end = Date.now() + Math.max(1, Math.min(LIM.fetch, +ms || LIM.fetch));
    const post = async function (tok) {
      const r = await fetch(ep, {
        method: 'POST',
        headers: {
          authorization: 'bearer ' + tok,
          'apns-topic': env('APNS_TOPIC').trim() || 'io.github.goodmannerboy.hisclass',
          'apns-push-type': 'alert',
          'apns-priority': '10',
          'apns-expiration': String(Math.floor(Date.now() / 1000) + 86400),   // 웹 푸시의 TTL 86400 과 같은 하루
          'apns-collapse-id': lecTag(ids),
        },
        body: body,
        signal: AbortSignal.timeout(Math.max(1, end - Date.now())),
      });
      let reason = '';
      try { reason = String(JSON.parse(await r.text()).reason || ''); } catch (e) {}
      return { status: r.status, reason: reason };
    };
    if (!run.p) run.p = apnsToken(run, false);
    const tok = await run.p;
    let r = await post(tok);
    if (r.status === 403 && r.reason === 'ExpiredProviderToken') {
      // 한 번 부를 때 새 토큰은 한 번만(함께 거절된 폰들은 같은 새 토큰을 씀) · 폰마다 다시 보내기도 한 번만
      if (!run.renewed) {
        run.renewed = true;
        run.p = apnsToken(run, true);
      }
      const t2 = await run.p;
      if (t2 !== tok) r = await post(t2);
    }
    if (r.status !== 200) apnsWhy(run, r.reason || 'Http' + r.status);
    return apnsCode(r.status, r.reason);
  } catch (e) {
    const m = String((e && e.message) || '');
    apnsWhy(run, m === 'NoSecret' || m === 'BadKey' ? m : 'Network');
    return 0;
  }
}

// 폰 하나에 알림 하나: 돌려줌 = 푸시 서버의 상태 번호(201 · 404 · 410 …) · 못 보냄 · ms 안에 대답 없음 = 0
async function sendOne(it, k, jwt, changed, ms, run) {
  try {
    const ep = String(it.endpoint || '');
    if (!HOSTS.test(ep)) return 0;
    const ids = (Array.isArray(it.ids) ? it.ids : []).filter(function (x) { return UUID.test(String(x)); }).slice(0, 10);
    if (APNS.test(ep)) return await sendApns(ep, it, ids, run || apnsRun(jwt, changed), ms);
    const body = te.encode(JSON.stringify({ t: String(it.t || ''), b: String(it.b || ''), ids: ids }));
    if (body.length > 3000) return 0;
    const aud = new URL(ep).origin;
    const now = Date.now();
    let c = jwt[aud];
    if (!c || c.k !== k.pub || typeof c.t !== 'string' || !(c.exp - now / 1000 > 3600)) {
      const v = await vapidJwt(aud, k.pub, k.priv, now);
      c = jwt[aud] = { t: v.t, exp: v.exp, k: k.pub };
      changed();
    }
    const enc = await encrypt(body, it.p256dh, it.auth);
    const r = await fetch(ep, {
      method: 'POST',
      headers: {
        TTL: '86400',
        Urgency: 'high', // 11-17 «안 떴어»: normal 은 잠든 폰(안드로이드 절전 · 아이폰 우선순위 5)에서 늦게 옴 → high = 바로
        Topic: lecTopic(ids),
        'Content-Encoding': 'aes128gcm',
        'Content-Type': 'application/octet-stream',
        Authorization: 'vapid t=' + c.t + ', k=' + k.pub,
      },
      body: enc,
      signal: AbortSignal.timeout(Math.max(1, Math.min(LIM.fetch, +ms || LIM.fetch))),
    });
    try { await r.arrayBuffer(); } catch (e) {}
    return r.status;
  } catch (e) {
    return 0;
  }
}

function json(o, status) {
  return new Response(JSON.stringify(o), { status: status || 200, headers: { 'Content-Type': 'application/json' } });
}

// 한 번 부를 때: 꺼짐이면 끝 · 열쇠가 없으면 만들어 넣음 · 보낼 것을 받아 6개씩 보냄 · 묶음마다 결과를 적음(중간에 끊겨도 앞 묶음은 남음) · 대답은 개수만
async function handler(req) {
  if (req.method !== 'POST') return json({ lecPush: true, ok: false }, 405);
  const t0 = Date.now();
  try {
    let k = await rpc('lec__push_keys', {});
    if (!k || k.mode === 'off') return json({ lecPush: true, ok: true, mode: 'off', items: 0 });
    if (!k.pub || !k.priv) {
      const nk = await makeKeys();
      k = await rpc('lec__push_setkeys', { p_pub: nk.pub, p_priv: nk.priv });
      if (!k || !k.pub || !k.priv) return json({ lecPush: true, ok: false, err: 'keys' }, 500);
    }
    const c = await rpc('lec__push_claim', {});
    const items = c && Array.isArray(c.items) ? c.items : [];
    const jwt = k.jwt && typeof k.jwt === 'object' && !Array.isArray(k.jwt) ? k.jwt : {};
    let jwtChanged = false;
    const ap = apnsRun(jwt, function () { jwtChanged = true; });
    let pend = [];   // 아직 lec__push_done 에 못 적은 결과(적기가 실패하면 다음 묶음 때 같이 다시)
    let nRes = 0, nSent = 0, nGone = 0, nLate = 0;
    const flush = async function () {
      if (!pend.length && !jwtChanged) return true;
      const part = pend, jw = jwtChanged;
      try {
        const d = await rpc('lec__push_done', { p_res: part, p_jwt: jw ? jwt : null });
        pend = pend.slice(part.length);
        if (jw) jwtChanged = false;
        nSent += (d && d.sent) || 0;
        nGone += (d && d.gone) || 0;
        return true;
      } catch (e) {
        return false;
      }
    };
    let i = 0;
    for (; i < items.length; i += BATCH) {
      const left = LIM.send - (Date.now() - t0);
      if (left < 1000) break;
      const part = await Promise.all(items.slice(i, i + BATCH).map(async function (it) {
        const code = await sendOne(it, k, jwt, function () { jwtChanged = true; }, Math.min(LIM.fetch, left), ap);
        return { sub: it.sub, code: code, ids: it.ids };
      }));
      for (let j = 0; j < part.length; j++) pend.push(part[j]);
      nRes += part.length;
      await flush();
    }
    // 시간이 다 됨: 남은 폰은 보내지 않고 0 으로 적음
    for (; i < items.length; i++) {
      pend.push({ sub: items[i].sub, code: 0, ids: items[i].ids });
      nRes += 1;
      nLate += 1;
    }
    if (!(await flush())) return json({ lecPush: true, ok: false, err: 'lec__push_done', items: nRes }, 500);
    const out = { lecPush: true, ok: true, mode: k.mode, items: nRes, sent: nSent, gone: nGone, late: nLate };
    if (Object.keys(ap.why).length) out.apns = ap.why;   // 아이폰 앱에 못 보낸 까닭과 개수(애플의 reason 글자만)
    return json(out);
  } catch (e) {
    return json({ lecPush: true, ok: false, err: String((e && e.message) || e).slice(0, 80) }, 500);
  }
}

if (typeof Deno === 'undefined') {
  globalThis.LecPush = { b64u: b64u, unb64u: unb64u, cat: cat, hmac: hmac, encrypt: encrypt, vapidJwt: vapidJwt, makeKeys: makeKeys, sendOne: sendOne, lecTopic: lecTopic, lecTag: lecTag, apnsBody: apnsBody, apnsCode: apnsCode, handler: handler, HOSTS: HOSTS, LIM: LIM };
} else {
  Deno.serve(handler);
}
