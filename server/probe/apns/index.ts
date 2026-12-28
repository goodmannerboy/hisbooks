// @ts-nocheck
// 시험 기계에서만 씀: 이 실행기의 fetch 가 애플(HTTP/2 만 받음)에 닿는지 봄
//   그 자리에서 만든 가짜 열쇠로 애플 시험 주소에 한 번만 보냄 → 애플이 «열쇠가 틀림»이라고 답하면 닿은 것
const URL_TO = 'https://api.sandbox.push.apple.com/3/device/' + '0'.repeat(64);

function b64u(buf) {
  return btoa(String.fromCharCode(...new Uint8Array(buf))).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
}

Deno.serve(async () => {
  const te = new TextEncoder();
  const t0 = Date.now();
  try {
    const kp = await crypto.subtle.generateKey({ name: 'ECDSA', namedCurve: 'P-256' }, false, ['sign', 'verify']);
    const h = b64u(te.encode(JSON.stringify({ alg: 'ES256', kid: 'AAAAAAAAAA' })));
    const p = b64u(te.encode(JSON.stringify({ iss: 'AAAAAAAAAA', iat: Math.floor(t0 / 1000) })));
    const s = b64u(await crypto.subtle.sign({ name: 'ECDSA', hash: 'SHA-256' }, kp.privateKey, te.encode(h + '.' + p)));
    const r = await fetch(URL_TO, {
      method: 'POST',
      headers: {
        authorization: 'bearer ' + h + '.' + p + '.' + s,
        'apns-topic': 'io.github.goodmannerboy.hisclass',
        'apns-push-type': 'alert',
        'apns-priority': '10',
        'apns-expiration': String(Math.floor(t0 / 1000) + 86400),
        'apns-collapse-id': 'lec-new',
      },
      body: te.encode(JSON.stringify({ aps: { alert: { title: 'test', body: '' }, sound: 'default' }, ids: [] })),
      signal: AbortSignal.timeout(10000),
    });
    const text = (await r.text()).slice(0, 300);
    let reason = '';
    try { reason = String(JSON.parse(text).reason || ''); } catch (e) {}
    return Response.json({ status: r.status, reason: reason, apnsId: !!r.headers.get('apns-id'), text: reason ? '' : text, ms: Date.now() - t0 });
  } catch (e) {
    return Response.json({ status: 0, reason: '', err: String(e).slice(0, 300), ms: Date.now() - t0 });
  }
});
