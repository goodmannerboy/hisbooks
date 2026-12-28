// shim.js 를 브라우저 없이(가짜 창) 돌려 보는 빠른 시험:  node plain.js
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert');
const SRC = fs.readFileSync(path.join(__dirname, '..', 'Res', 'shim.js'), 'utf8');
const T = 'ab'.repeat(32), L1 = '5eed0000-0000-4000-8000-000000000001';

function open(o) {
  o = Object.assign({ perm: 'default', ask: 'granted', tok: T, env: 'prod', keep: {}, store: {}, init: true }, o);
  const map = new Map(Object.entries(o.store)), calls = [], on = {};
  class Storage {
    getItem(k) { return map.has(String(k)) ? map.get(String(k)) : null; }
    setItem(k, v) { map.set(String(k), String(v)); }
    removeItem(k) { map.delete(String(k)); }
    clear() { map.clear(); }
  }
  let sub = !!o.on;
  const doc = {
    baseURI: 'https://h/hisbooks/class.html', visibilityState: 'visible', readyState: 'complete', body: {},
    getElementById: () => ({ firstChild: {} }), addEventListener: (t, f) => { (on['d' + t] = on['d' + t] || []).push(f); }
  };
  const w = {
    document: doc, navigator: {}, Storage, localStorage: new Storage(), URL, DOMException, setTimeout, Uint8Array, Promise, TypeError, Error, JSON, Object, Date, String, Array,
    location: { origin: 'https://h' }, requestAnimationFrame: (f) => setTimeout(f, 1),
    PageTransitionEvent: function (t, i) { this.type = t; this.persisted = i.persisted; },
    addEventListener: (t, f) => { (on[t] = on[t] || []).push(f); }, dispatchEvent: (e) => (on[e.type] || []).forEach((f) => f(e)),
    webkit: { messageHandlers: { hc: { postMessage: async (m) => {
      calls.push(JSON.parse(JSON.stringify(m)));
      if (m.f === 'ask') { if (o.perm === 'default') o.perm = o.ask; return o.perm; }
      if (m.f === 'sub') { sub = !!o.tok; return { tok: o.tok, env: o.env }; }
      if (m.f === 'cur') return { tok: sub ? o.tok : '', env: o.env };
      if (m.f === 'unsub') sub = false;
      return true;
    } } } }
  };
  w.window = w; w.top = w;
  if (o.init) w.__hcInit = { perm: o.perm, keep: o.keep, env: o.env, ver: '1.0' };
  vm.runInNewContext(SRC, w);
  return { w, o, map, calls, on, n: (f) => calls.filter((c) => c.f === f).length, last: (f) => calls.filter((c) => c.f === f).pop() };
}
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
const b64 = (b) => Buffer.from(new Uint8Array(b)).toString('base64').replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
const cases = {
  async '앱이 아니면 아무것도 안 함'() { const p = open({ init: false }); assert.equal(p.w.__hcOpen, undefined); assert.equal(p.w.navigator.serviceWorker, undefined); },
  async '허락 → 구독 값'() {
    const p = open(), N = p.w.Notification, sw = p.w.navigator.serviceWorker;
    assert.equal(N.permission, 'default');
    const reg = await sw.register('class-sw.js', { scope: './class.html' });
    assert.equal(reg.scope, 'https://h/hisbooks/class.html');
    await assert.rejects(reg.pushManager.subscribe({}), { name: 'NotAllowedError' });
    let cb = 0; assert.equal(await N.requestPermission(() => { cb += 1; }), 'granted'); assert.equal(cb, 1);
    assert.equal(await reg.pushManager.getSubscription(), null);
    const s = await reg.pushManager.subscribe({});
    assert.equal(s.endpoint, 'https://api.push.apple.com/3/device/' + T);
    assert.equal(b64(s.getKey('p256dh')).length, 87); assert.equal(b64(s.getKey('auth')).length, 22);
    assert.equal((await reg.pushManager.getSubscription()).endpoint, s.endpoint);
    await s.unsubscribe(); assert.equal(await reg.pushManager.getSubscription(), null);
  },
  async '거절 · 토큰 없음 · 시험 판 주소'() {
    let p = open({ ask: 'denied' }); assert.equal(await p.w.Notification.requestPermission(), 'denied');
    p = open({ perm: 'granted', tok: '' }); await assert.rejects((await p.w.navigator.serviceWorker.ready).pushManager.subscribe({}));
    p = open({ perm: 'granted', env: 'dev' }); assert.match((await (await p.w.navigator.serviceWorker.ready).pushManager.subscribe({})).endpoint, /^https:\/\/api\.sandbox\.push\.apple\.com\/3\/device\//);
  },
  async '알림을 누름 · 폰 안 알림'() {
    const p = open({ perm: 'granted' }), got = [];
    assert.equal(p.w.__hcOpen([L1]), false);
    p.w.navigator.serviceWorker.addEventListener('message', (e) => got.push(e.data));
    assert.equal(p.w.__hcOpen([L1, L1.toUpperCase(), 'x', 3]), true);
    assert.equal(JSON.stringify(got), JSON.stringify([{ type: 'lec-open', ids: [L1] }]));
    await (await p.w.navigator.serviceWorker.ready).showNotification('가', { body: '나', data: { ids: [L1] } });
    assert.equal(p.last('note').t + p.last('note').b, '가나');
  },
  async '돌아왔을 때 허락 상태'() {
    const p = open(); let n = 0;
    p.w.addEventListener('pageshow', (e) => { if (e.persisted) n += 1; });
    p.w.__hcPerm('default'); assert.equal(n, 0);
    p.w.__hcPerm('granted'); assert.equal(n, 1); assert.equal(p.w.Notification.permission, 'granted');
    p.w.__hcPerm('granted', true); assert.equal(n, 2);
  },
  async '지킴이: 알림 · 되돌림 · 나가기'() {
    let p = open(); await wait(5);
    p.w.localStorage.setItem('lec-key', '"k"'); p.w.localStorage.setItem('lec-kids', '[]'); p.w.localStorage.setItem('other', 'x'); await wait(5);
    assert.equal(p.n('keep'), 1); assert.deepEqual(p.last('keep').v, { 'lec-key': '"k"', 'lec-kids': '[]', 'lec-inv-x': null });
    p.w.localStorage.removeItem('lec-key'); p.w.localStorage.removeItem('lec-kids'); await wait(5);
    assert.equal(p.last('keep').v['lec-key'], null); assert.equal(p.map.get('hc-out'), '1');
    const keep = { 'lec-key': '"k"', 'lec-kids': '[1]' };
    p = open({ keep }); await wait(5);   /* 저장이 지워짐 */
    assert.equal(p.map.get('lec-key'), '"k"'); assert.equal(p.map.get('lec-kids'), '[1]'); assert.equal(p.n('keep'), 0); assert.equal('keep' in p.w.__hcInit, false);
    p = open({ keep, store: { 'hc-out': '1' } }); await wait(5);   /* 나가기 뒤 */
    assert.equal(p.map.has('lec-key'), false); assert.equal(p.last('keep').v['lec-key'], null);
    p = open({ keep, store: { 'lec-key': '"new"' } }); await wait(5);   /* 웹 것이 먼저 */
    assert.equal(p.map.get('lec-key'), '"new"'); assert.equal(p.last('keep').v['lec-key'], '"new"');
  },
  async '첫 그림 신호 한 번'() { const p = open(); await wait(500); assert.equal(p.n('up'), 1); }
};
(async () => {
  let bad = 0;
  for (const [k, f] of Object.entries(cases)) { try { await f(); console.log('통과  ' + k); } catch (e) { bad += 1; console.log('실패  ' + k + ' — ' + e.message.split('\n')[0]); } }
  console.log('모두 ' + Object.keys(cases).length + ' · 실패 ' + bad);
  process.exit(bad ? 1 : 0);
})();
