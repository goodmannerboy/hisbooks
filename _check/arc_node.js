/* his-arc 크롬 없는 시험의 밑판 — index.html 에서 «진짜 관문»과 «진짜 앱 클래스»를 뽑아 흉내 낸 저장소 · 시계 · 클라우드 위에서 돌린다.
   저장소: 글자 수 상한(cap) · 쓰기 N번째에서 꺼짐(crashAt) · 탭 여럿이 한 저장소. 시계: 가상(빠르게 감음). 클라우드: 줄 저장 · 열쇠 차례를 바꿔 돌려줌(JSONB 흉내).
   실제 클라우드 · 실제 자료는 쓰지 않는다. 자료는 모두 지어낸 것. */
'use strict';
const fs = require('fs'), vm = require('vm');
const RealDate = Date;

function extract(file, arcOn, min) {
  const t = fs.readFileSync(file, 'utf8');
  const pick = (mark) => { const i = t.indexOf(mark); if (i < 0) throw new Error('no ' + mark); let s = t.lastIndexOf('<script', i); s = t.indexOf('>', s) + 1; const e = t.indexOf('<\\/script>', i); return JSON.parse('"' + t.slice(s, e).replace(/\r/g, '').replace(/\n/g, '\\n') + '"'); };
  let gate = pick("var DATA_KEY = 'his-sys-v4'"), app = pick('let data = null;');
  if (arcOn !== undefined) { if (gate.split(/var ARC_ON = [01],/).length !== 2) throw new Error('ARC_ON'); gate = gate.replace(/var ARC_ON = [01],/, 'var ARC_ON = ' + (arcOn ? 1 : 0) + ','); }   // 안 적으면 그 판 그대로(§8-318 부터 켜져 나간다) · true = 켬 · false = 끔
  if (min) gate = gate.replace('ARC_MIN = 4000', 'ARC_MIN = ' + min);
  gate = gate.replace('return { ok: !!SP, get: get,', 'return { _t: { unz: unz, pack: pack, unpack: unpack, inflate: inflate, plan: plan, zip: zip, land: land, gc: gc, demote: demote, work: work, keys: keys, h32: h32 }, ok: !!SP, get: get,');
  // 시험이 들여다볼 창 하나(내보낸 코드에는 없음)
  const tail = gate.lastIndexOf('})();');
  gate = gate.slice(0, tail) + '\ntry { window.__T = { fullV: function(){ return fullV; }, setFull: function(v){ fullV = v; }, seen: function(){ return _ptSeenGet(); }, merge: mergeAppData, split: _ptSplit, sig: sigOf, sput: _ptSeenPut, ssave: _ptSeenSave, bytes: _ptBytes, recheck: function(){ return _ptRecheck; }, poll: silentKioskRefresh, diff: _ptDiff, push: function(v){ schedulePush(v, 1); }, arc: (typeof ARC === "undefined") ? null : ARC }; } catch(e){}\n' + gate.slice(tail);
  return { gate: new vm.Script(gate, { filename: 'gate.js' }), app: new vm.Script(app + '\n;globalThis.__C = Component;', { filename: 'app.js' }), gateText: gate };
}

class Clock {
  constructor(t0) { this.now = t0; this.q = []; this.n = 0; this.busy = 0; }
  add(fn, ms, every, own) { const id = ++this.n; this.q.push({ id, at: this.now + Math.max(0, Number(ms) || 0), fn, every: every ? Math.max(1, Number(ms) || 1) : 0, own }); return id; }
  del(id) { this.q = this.q.filter((x) => x.id !== id); }
  async settle() { let quiet = 0; while (quiet < 3) { await new Promise((r) => setImmediate(r)); quiet = this.busy > 0 ? 0 : quiet + 1; } }
  async run(ms) { const end = this.now + ms; await this.settle();
    for (;;) { let b = null; for (const x of this.q) if (x.at <= end && (!b || x.at < b.at || (x.at === b.at && x.id < b.id))) b = x; if (!b) break;
      if (b.at > this.now) this.now = b.at; if (b.every) b.at = this.now + b.every; else this.q = this.q.filter((x) => x !== b);
      if (!b.own.dead) { try { b.fn(); } catch (e) { if (!b.own.dead) (b.own.errs || (b.own.errs = [])).push(String(e && e.stack || e).slice(0, 300)); } } await this.settle(); }
    this.now = end; }
}

class Disk {
  constructor(cap) { this.m = new Map(); this.cap = cap || 5242880; this.ops = 0; this.log = null; }
  used() { let n = 0; for (const [k, v] of this.m) n += k.length + v.length; return n; }
  clone() { const d = new Disk(this.cap); d.m = new Map(this.m); return d; }
  obj(skip) { const o = {}; for (const k of [...this.m.keys()].sort()) if (!(skip || []).includes(k)) o[k] = this.m.get(k); return o; }
}

const norm = (x) => { if (Array.isArray(x)) return x.map(norm); if (x && typeof x === 'object') { const o = {}; Object.keys(x).sort((a, b) => (a.length - b.length) || (a < b ? -1 : 1)).forEach((k) => { o[k] = norm(x[k]); }); return o; } return x; };
class Cloud {
  constructor(clock) { this.rows = {}; this.clock = clock; this.log = []; this.hist = {}; this.fail = false; this.lag = 40; }
  put(id, data, at) { this.rows[id] = { id, data: norm(JSON.parse(JSON.stringify(data))), updated_at: at || new RealDate(this.clock.now).toISOString() }; }
  // 시각 칸은 진짜 서버(timestamptz)처럼: 내줄 때는 «+00:00» 꼴 · 견줄 때는 글자가 아니라 순간으로(마이크로초까지)
  static pgK(s) { const m = /\.(\d+)/.exec(String(s)); return RealDate.parse(String(s).replace(/\.\d+/, '')) + '.' + ((m ? m[1] : '') + '000000').slice(0, 6); }
  static pgT(s) { return String(s).replace(/\.(\d*?)0*Z$/, (m, d) => (d ? '.' + d : '') + '+00:00').replace(/Z$/, '+00:00'); }
  hit(r, f) { return f.every(([op, k, v]) => { const x = r[k]; if (op === 'eq') return (k === 'updated_at') ? Cloud.pgK(x) === Cloud.pgK(v) : x === v; if (op === 'like') return String(x).startsWith(String(v).replace(/%$/, '')); if (op === 'lt') return String(x) < String(v); if (op === 'in') return v.includes(x); if (op === 'or') return r.id === 'main' || r.id.startsWith('pt-'); return true; }); }
  call(dev, b) { const data = b.table === 'app_state'; const isD = (x) => x === 'main' || String(x).startsWith('pt-');
    if (this.fail) return { data: null, error: { message: 'HTTP 503' }, status: 503 }; if (!data) return { data: b.single ? null : [], error: null, status: 200 };
    const wr = (L) => { const d = L.filter((x) => isD(x.id)); if (d.length) this.log.push({ t: this.clock.now, dev, k: 'push', ids: d.map((x) => x.id), n: JSON.stringify(d).length });
      L.forEach((x) => { this.rows[x.id] = { id: x.id, data: norm(JSON.parse(JSON.stringify(x.data))), updated_at: x.updated_at, client_id: x.client_id }; if (isD(x.id)) (this.hist[x.id] = this.hist[x.id] || []).push({ dev, data: this.rows[x.id].data }); }); };
    // (§8-318) 앱은 «읽은 그대로일 때만» 고친다: update … eq id · eq updated_at → 맞은 줄의 id 만 돌려준다(그 사이 바뀌었으면 빈 목록). dup = 없을 때만 넣기
    const ret = (r, at) => (/updated_at/.test(b.ret || '') ? { id: r.id, updated_at: Cloud.pgT(at) } : { id: r.id });
    if (b.op === 'upsert') { let L = Array.isArray(b.payload) ? b.payload : [b.payload]; if (b.dup) L = L.filter((x) => !this.rows[x.id]); wr(L); return { data: b.dup ? L.map((x) => ret(x, x.updated_at)) : null, error: null, status: 200 }; }
    if (b.op === 'update') { if (this.noPatch) return { data: null, error: { message: 'method not allowed', code: '' }, status: 405 };   // noPatch = 이 꼴을 안 받는 서버 · deaf = 거름이 안 먹어 늘 0줄이라 하는 서버(시험용)
      const L = this.deaf ? [] : Object.values(this.rows).filter((r) => this.hit(r, b.f)); if (!L.length) this.log.push({ t: this.clock.now, dev, k: 'miss', ids: b.f.filter((x) => x[1] === 'id').map((x) => x[2]) });
      wr(L.map((r) => Object.assign({}, r, b.payload))); return { data: L.map((r) => ret(r, b.payload.updated_at)), error: null, status: 200 }; }
    if (b.op === 'delete') { Object.keys(this.rows).forEach((id) => { if (this.hit(this.rows[id], b.f)) delete this.rows[id]; }); return { data: null, error: null, status: 200 }; }
    const out = Object.values(this.rows).filter((r) => this.hit(r, b.f)); const wd = b.cols === '*' || /\bdata\b/.test(b.cols);
    if (out.some((r) => isD(r.id)) || b.f.some((x) => x[0] === 'or')) this.log.push({ t: this.clock.now, dev, k: wd ? 'pull' : 'check', ids: wd ? out.map((r) => r.id) : [] });
    const o2 = JSON.parse(JSON.stringify(out.map((r) => (wd ? Object.assign({}, r, { updated_at: Cloud.pgT(r.updated_at) }) : { id: r.id, updated_at: Cloud.pgT(r.updated_at) })))); return { data: b.single ? (o2[0] || null) : o2, error: null, status: 200 }; }
  // 올린 횟수는 «차례»로 센다 — 줄마다 요청이 따로라(§8-318 · 달별 줄 먼저 · main 나중) 같은 기기가 1.5초 안에 잇따라 올린 것은 한 차례
  count(k, since, dev) { const L = this.log.filter((x) => x.k === k && x.t >= (since || 0) && (!dev || x.dev === dev)); if (k !== 'push') return L.length; const last = {}; let n = 0; L.forEach((x) => { if (!(x.dev in last) || x.t - last[x.dev] > 1500) n++; last[x.dev] = x.t; }); return n; }
}

class Crash extends Error {}
let tabN = 0;
/* 탭 하나. o = { code, disk, clock, cloud, dev, app, search } */
function openTab(o) {
  const own = { dead: false, errs: [], crashAt: null, disk: o.disk, ops: 0, dev: o.dev || 'A', id: ++tabN, reloads: 0 };
  const { disk, clock, cloud } = o; const sess = new Map(o.sess || []); own.sess = sess;
  const tick = (what, k, v) => { if (own.dead) throw new Crash('dead'); own.ops++; if (own.onOp) { const f = own.onOp; f(own.ops, what, k); } if (own.crashAt !== null && own.ops >= own.crashAt) { own.dead = true; throw new Crash('crash'); } };
  const host = (m, limit) => ({ get: (k) => (own.dead ? null : (m().has(k) ? m().get(k) : null)),
    set: (k, v) => { tick('set', k, v); if (limit) { const u = disk.used() - (m().has(k) ? k.length + m().get(k).length : 0) + k.length + v.length; if (u > disk.cap) { const e = new Error('QuotaExceededError'); e.name = 'QuotaExceededError'; throw e; } } m().set(k, v); if (disk.log) disk.log.push(['set', k, v.length]); },
    del: (k) => { tick('del', k); m().delete(k); if (disk.log) disk.log.push(['del', k]); }, clear: () => m().clear(), key: (i) => { const a = [...m().keys()]; return i < a.length ? a[i] : null; }, len: () => m().size });
  const lis = {}; const timers = { add: (f, ms, ev) => clock.add(typeof f === 'function' ? f : () => {}, ms, ev, own), del: (i) => clock.del(i) };
  const g = { console: { log() {}, warn(...a) { (own.warns = own.warns || []).push(a.map(String).join(' ').slice(0, 200)); }, error() {}, info() {}, debug() {} }, __hl: host(() => disk.m, true), __hs: host(() => sess, false), __lis: lis, __now: () => clock.now,
    setTimeout: (f, ms) => timers.add(f, ms, false), clearTimeout: (i) => timers.del(i), setInterval: (f, ms) => timers.add(f, ms, true), clearInterval: (i) => timers.del(i),
    TextEncoder, TextDecoder, CompressionStream, URL, Blob, confirm: () => true, alert() {}, fetch: () => new Promise(() => {}),
    Response: class { constructor(s) { this.r = new Response(s); } arrayBuffer() { clock.busy++; return this.r.arrayBuffer().finally(() => { clock.busy--; }); } },
    requestIdleCallback: (f) => timers.add(() => f({ timeRemaining: () => 40, didTimeout: false }), 1, false), requestAnimationFrame: (f) => timers.add(f, 16, false),
    __q: (b) => new Promise((res) => { if (own.dead) return; clock.add(() => { const r = cloud.call(own.dev, b); clock.add(() => res(r), cloud.lag, false, own); }, cloud.lag, false, { dead: false }); }) };
  const ctx = vm.createContext(g); own.ctx = ctx; own.lis = lis;
  vm.runInContext(`var window = globalThis, self = globalThis;
    (function(){ var D0 = Date; function D(a, b, c, d, e, f, g){ if (!(this instanceof D)) return new D0(__now()).toString(); var n = arguments.length; var x = n === 0 ? new D0(__now()) : n === 1 ? new D0(a) : new D0(a, b, c === undefined ? 1 : c, d || 0, e || 0, f || 0, g || 0); Object.setPrototypeOf(x, D.prototype); return x; }
      D.prototype = Object.create(D0.prototype); D.prototype.constructor = D; D.now = function(){ return __now(); }; D.parse = D0.parse; D.UTC = D0.UTC; globalThis.Date = D; })();
    class Storage { constructor(h){ Object.defineProperty(this, '_h', { value: h, enumerable: false }); } get length(){ return this._h.len(); } key(i){ return this._h.key(i); } getItem(k){ return this._h.get(String(k)); } setItem(k, v){ this._h.set(String(k), String(v)); } removeItem(k){ this._h.del(String(k)); } clear(){ this._h.clear(); } }
    globalThis.Storage = Storage; var localStorage = new Storage(__hl), sessionStorage = new Storage(__hs);
    function mkEl(){ var o = { style: {}, dataset: {}, classList: { add(){}, remove(){}, contains(){ return false; }, toggle(){} }, children: [], textContent: '', value: '', tagName: 'DIV' };
      return new Proxy(o, { get: function(t, k){ if (k in t) return t[k]; if (k === 'parentNode' || k === 'firstChild' || k === 'nextSibling' || k === 'offsetParent') return null; if (k === Symbol.toPrimitive) return function(){ return ''; }; if (typeof k !== 'string') return undefined; if (/^(append|remove|insert|set|add|focus|blur|click|scroll|replace)/.test(k)) return function(){}; if (/^get|^query|^closest|^matches|^contains/.test(k)) return function(){ return k === 'querySelectorAll' ? [] : (k === 'getBoundingClientRect' ? { left: 0, top: 0, width: 0, height: 0 } : null); }; return undefined; } }); }
    var document = { hidden: false, visibilityState: 'visible', activeElement: null, documentElement: mkEl(), body: mkEl(), head: mkEl(), title: '', readyState: 'complete', cookie: '', getElementById: function(){ return null; }, querySelector: function(){ return null; }, querySelectorAll: function(){ return []; }, createElement: function(){ return mkEl(); }, createTextNode: function(){ return mkEl(); }, createDocumentFragment: function(){ return mkEl(); }, addEventListener: function(n, f){ (__lis['d:' + n] = __lis['d:' + n] || []).push(f); }, removeEventListener: function(){}, fonts: { ready: Promise.resolve(), load: function(){ return Promise.resolve([]); }, addEventListener: function(){} } };
    window.addEventListener = function(n, f){ (__lis[n] = __lis[n] || []).push(f); }; window.removeEventListener = function(){}; window.dispatchEvent = function(e){ (__lis[e.type] || []).slice().forEach(function(f){ f(e); }); return true; };
    class Event { constructor(t){ this.type = t; } } class CustomEvent extends Event {} class DCLogic { constructor(p){ this.props = p || {}; this.state = {}; } setState(f, cb){ var n = (typeof f === 'function') ? f(this.state, this.props) : f; if (n) this.state = Object.assign({}, this.state, n); if (cb) cb.call(this); } forceUpdate(){} }
    var navigator = { onLine: true, userAgent: 'node-test', language: 'ko' }, history = { scrollRestoration: 'auto', replaceState(){} }, screen = { width: 1400, height: 900 }; window.innerWidth = 1400; window.innerHeight = 900; window.scrollTo = function(){}; window.matchMedia = function(){ return { matches: false, addListener(){}, addEventListener(){} }; }; window.getComputedStyle = function(){ return {}; };
    var performance = { now: function(){ return __now() % 1e7; } };
    class MutationObserver { observe(){} disconnect(){} } class ResizeObserver { observe(){} disconnect(){} unobserve(){} } class IntersectionObserver { observe(){} disconnect(){} unobserve(){} } class Image {}
    window.supabase = { createClient: function(){ function B(t){ this.b = { table: t, op: 'select', cols: '*', f: [], single: false }; } var P = B.prototype;
      P.select = function(c){ if (this.b.op === 'select') this.b.cols = c || '*'; else this.b.ret = c || '*'; return this; }; ['eq', 'like', 'lt', 'in'].forEach(function(k){ P[k] = function(a, v){ this.b.f.push([k, a, v]); return this; }; }); P.or = function(s){ this.b.f.push(['or', '', s]); return this; }; P.order = function(){ return this; }; P.limit = function(){ return this; }; P.maybeSingle = function(){ this.b.single = true; return this; };
      P.upsert = function(p, o){ this.b.op = 'upsert'; this.b.dup = !!(o && o.ignoreDuplicates); this.b.payload = JSON.parse(JSON.stringify(p)); return this; }; P.update = function(p){ this.b.op = 'update'; this.b.payload = JSON.parse(JSON.stringify(p)); return this; }; P['delete'] = function(){ this.b.op = 'delete'; return this; }; P.then = function(a, c){ return __q(this.b).then(a, c); };
      return { from: function(t){ return new B(t); }, rpc: function(){ return Promise.resolve({ data: null, error: { code: 'PGRST202' }, status: 404 }); }, channel: function(){ var c = { on: function(){ return c; }, subscribe: function(){ return c; } }; return c; }, storage: { from: function(){ return { upload: function(){ return Promise.resolve({}); }, list: function(){ return Promise.resolve({ data: [] }); } }; } },
        auth: { getSession: function(){ return Promise.resolve({ data: { session: { user: { email: 'benjamin@his.kr', user_metadata: {} } } }, error: null }); }, signOut: function(){ return Promise.resolve({}); } } }; } };`, ctx);
  ctx.location = { search: o.search || '', origin: 'http://x', pathname: '/', href: 'http://x/', hostname: 'x', reload() { own.reloads++; own.dead = true; }, replace() { own.reloads++; own.dead = true; } };
  if (o.seed) vm.runInContext('(function(){ var s = ' + (o.seed | 0) + '; Math.random = function(){ s = (s + 0x6D2B79F5) | 0; var t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; })();', ctx);
  try { o.code.gate.runInContext(ctx); if (o.app !== false && !own.dead) { o.code.app.runInContext(ctx); own.L = vm.runInContext('window.__L = new __C({}); __L.state = Object.assign({}, __L.state); __L', ctx); try { vm.runInContext('__L.componentDidMount()', ctx); } catch (e) { own.errs.push('mount ' + e.message); } } }
  catch (e) { if (!own.dead) throw e; }
  own.get = () => vm.runInContext("localStorage.getItem('his-sys-v4')", ctx);
  own.set = (t) => { ctx.__v = t; try { vm.runInContext("localStorage.setItem('his-sys-v4', __v)", ctx); } finally { ctx.__v = null; } };
  own.ev = (s) => vm.runInContext(s, ctx);
  own.close = () => { own.dead = true; };
  own.show = () => { try { vm.runInContext("document.visibilityState='visible'; document.hidden=false;", ctx); (lis['d:visibilitychange'] || []).forEach((f) => f()); (lis.focus || []).forEach((f) => f()); } catch (e) {} };
  own.hide = () => { try { vm.runInContext("document.visibilityState='hidden'; document.hidden=true;", ctx); (lis['d:visibilitychange'] || []).forEach((f) => f()); (lis.pagehide || []).forEach((f) => f()); } catch (e) {} };
  return own;
}
/* 켜고 관문이 끝날 때까지(새로고침 한 번 포함) */
async function boot(o, ms) { let t = openTab(o); await o.clock.run(1500); let n = 0; while (t.reloads && n++ < 3) { t = openTab(Object.assign({}, o, { sess: t.sess })); await o.clock.run(1500); } if (ms) await o.clock.run(ms); return t; }

module.exports = { extract, Clock, Disk, Cloud, Crash, openTab, boot, norm, vm };
