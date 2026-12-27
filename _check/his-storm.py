# -*- coding: utf-8 -*-
"""동기화 폭주 검사 (his-storm) — 가만히 둔 기기 두 대가 클라우드에 «전체»를 쓰지 않는지.

    py _check/his-storm.py

왜: 2026-10-10 밤, 기기끼리 «받으면 2초 뒤 전체를 다시 올리기»를 끝없이 주고받아
(화면 켠 기기 2대면 분당 전체 쓰기 5번 · 4대면 20번) 클라우드 DB 가 디스크 한도를 다 쓰고 멈췄다.
이 검사는 진짜 로그인 관문·동기화 코드를 그대로 돌리고, 클라우드만 가짜(이 파일 안의 로컬 서버)로 바꿔
«누가 언제 전체를 쓰고 읽는지»를 센다. 실제 클라우드에는 아무것도 보내지 않는다.

보는 것
  1 가만히 40초 — 전체 보내기 0 · 전체 받기 0 (작은 확인만)
  2 한 기기에서 고치면 — 보내기 딱 1번, 다른 기기는 받기만 하고 다시 올리지 않음
  3 고친 것이 다른 기기 화면에 뜸
  4 3초마다 15번 고쳐도 전체 보내기는 20초에 한 번꼴(4번 이하) · 마지막 것은 다른 기기에 뜸
    (2026-10-20 Supabase «Disk IO Budget» 경고 — 예전엔 고칠 때마다 2초 뒤 줄 하나 약 2MB 를 통째로 올렸다. v33.365 에 돌리면 15번)
  5 줄 나누기(v33.369~): 클라우드가 main + pt-… 줄로 나뉨 · main 에 일지 기록이 없음 ·
    일지 임시 입력 한 칸을 고치면 pt-draft 줄만 올리고 받는 기기도 그 줄만 받음(main 은 안 씀)
  6 오늘 등원(키오스크) · 오늘 결석 예정(PC)은 main 에 — 알림톡 서버는 main 의 «오늘» 것만 읽는다(§8-S4 · 못 보면 오발송)
동기화(로그인 관문의 보내기·받기)를 고쳤으면 반드시 돌릴 것. 기록: CLAUDE.md 맨 끝 §8-S1 · §8-S2 · §8-S3.
"""
import io
import json
import os
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

try:
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace", line_buffering=True)
except Exception:
    pass

from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX = os.path.join(REPO, "index.html")
SEED_TS = "2026-10-10T10:00:00.000Z"

# 가짜 클라우드 라이브러리 — 앱이 쓰는 호출만 흉내 낸다(실제 Supabase 대신 /__cloud 와 말함)
FAKE_LIB = r"""
(function () {
  function dev() { try { return String(localStorage.getItem('__DEV') || '?'); } catch (e) { return '?'; } }
  function call(body) {
    body.dev = dev();
    return fetch('/__cloud', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) })
      .then(function (r) { return r.text().then(function (t) { var j = null; try { j = JSON.parse(t); } catch (e) { j = null; }
        if (!r.ok) return { data: null, error: { message: (j && j.message) || ('HTTP ' + r.status), code: (j && j.code) || '' }, status: r.status };
        var out = j || { data: null, error: null }; out.status = r.status; return out; }); })
      .catch(function () { return { data: null, error: { message: 'TypeError: Failed to fetch', code: '' }, status: 0 }; });
  }
  function B(t) { this.table = t; this.op = 'select'; this.cols = '*'; this.f = []; this.single = false; this.payload = null; }
  B.prototype.select = function (c) { if (this.op !== 'upsert' && this.op !== 'update' && this.op !== 'delete') this.op = 'select'; this.cols = c || '*'; return this; };
  B.prototype.eq = function (k, v) { this.f.push(['eq', k, v]); return this; };
  B.prototype.like = function (k, v) { this.f.push(['like', k, v]); return this; };
  B.prototype.lt = function (k, v) { this.f.push(['lt', k, v]); return this; };
  B.prototype['in'] = function (k, v) { this.f.push(['in', k, v]); return this; };
  B.prototype.or = function (s) { this.f.push(['or', '', s]); return this; };
  B.prototype.order = function () { return this; };
  B.prototype.maybeSingle = function () { this.single = true; return this; };
  B.prototype.upsert = function (p, o) { this.op = 'upsert'; this.dup = !!(o && o.ignoreDuplicates); this.payload = p; return this; };
  B.prototype.update = function (p) { this.op = 'update'; this.payload = p; return this; };
  B.prototype['delete'] = function () { this.op = 'delete'; return this; };
  B.prototype.then = function (ok, bad) { return call({ table: this.table, op: this.op, cols: this.cols, f: this.f, single: this.single, payload: this.payload, dup: !!this.dup }).then(ok, bad); };
  window.supabase = { createClient: function () { return {
    from: function (t) { return new B(t); },
    channel: function () { var c = { on: function () { return c; }, subscribe: function () { return c; } }; return c; },
    auth: { getSession: function () { return Promise.resolve({ data: { session: { user: { email: 'benjamin@his.kr', user_metadata: {} } } }, error: null }); },
            signOut: function () { return Promise.resolve({ error: null }); },
            signInWithPassword: function () { return Promise.resolve({ data: { session: null }, error: { message: 'test' } }); } } }; } };
})();
"""

FIBER = '''() => { const seen=new Set();
  const walk=(n,d)=>{ if(!n||d>500||seen.has(n))return null; seen.add(n);
    const s=n.stateNode; if(s&&s.constructor&&s.constructor.name==="StreamableComponent"&&s.logic&&s.logic.state&&s.logic.state.data)return s.logic;
    return walk(n.child,d+1)||walk(n.sibling,d+1); };
  for(const el of document.querySelectorAll("*")){ const k=Object.keys(el).find(x=>x.startsWith("__reactFiber")); if(!k)continue;
    let f=el[k]; while(f.return)f=f.return; const L=walk(f,0); if(L){window.__L=L;return true;} } return false; }'''

CT = {".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8", ".png": "image/png",
      ".ico": "image/x-icon", ".webmanifest": "application/manifest+json", ".json": "application/json"}


def jsonb_norm(x):
    """실제 클라우드(JSONB)처럼 키 순서를 바꿔 보관한다 — «같은가»를 글자 비교로 하면 여기서 걸린다"""
    if isinstance(x, dict):
        ks = sorted(x.keys(), key=lambda k: (len(k.encode("utf-8")), k.encode("utf-8")))
        return {k: jsonb_norm(x[k]) for k in ks}
    if isinstance(x, list):
        return [jsonb_norm(v) for v in x]
    return x


class Cloud(object):
    def __init__(self):
        self.rows = {}
        self.log = []          # (초, 기기, 종류)  종류 = push | pull | check | etc
        self.pushes = []       # (초, 기기, [올린 줄 id]) — 줄을 나눈 뒤로는 한 번에 여러 줄
        self.pulls = []        # (초, 기기, [받은 줄 id])
        self.lock = threading.Lock()
        self.t0 = time.time()

    def match(self, rid, row, f):
        for kind, k, v in f:
            val = rid if k == "id" else row.get(k)
            if kind == "eq" and val != v:
                return False
            if kind == "like" and not str(val).startswith(str(v).rstrip("%")):
                return False
            if kind == "lt" and not (str(val) < str(v)):
                return False
            if kind == "in" and rid not in (v or []):
                return False
            if kind == "or":
                hit = False
                for cond in str(v).split(","):
                    col, op, cv = cond.split(".", 2)
                    cval = rid if col == "id" else row.get(col)
                    if (op == "eq" and cval == cv) or (op == "like" and str(cval).startswith(cv.replace("*", "%").rstrip("%"))):
                        hit = True
                if not hit:
                    return False
        return True

    def handle(self, b):
        op, f, cols, p = b.get("op"), (b.get("f") or []), (b.get("cols") or "*"), b.get("payload")

        def datarow(x):          # 데이터 줄(main · 줄 나누기 뒤 pt-…)
            return str(x) == "main" or str(x).startswith("pt-")
        main = any((k == "id" and k0 == "eq" and datarow(v)) or (k0 == "in" and any(datarow(x) for x in (v or []))) or (k0 == "or" and "main" in str(v))
                   for k0, k, v in f)
        ups = (p if isinstance(p, list) else ([p] if isinstance(p, dict) else []))
        kind = "etc"
        if op == "upsert" and any(datarow((x or {}).get("id")) for x in ups):
            kind = "push"
        elif op == "update" and main:
            kind = "push"
        elif op == "select" and main and "data" not in cols:
            kind = "check"
        elif op == "select" and main and "data" in cols:
            kind = "pull"
        with self.lock:
            self.log.append((time.time() - self.t0, b.get("dev", "?"), kind))
            if kind == "push" and op == "upsert":
                self.pushes.append((time.time() - self.t0, b.get("dev", "?"), [str((x or {}).get("id")) for x in ups]))
            if op == "upsert" and b.get("dup"):       # 없을 때만 넣기(ignoreDuplicates) — 이미 있는 줄은 그대로 두고 · 넣은 줄의 id 만
                p = [x for x in ups if x.get("id") not in self.rows]
                for pp in p:
                    self.rows[pp.get("id")] = {k: (jsonb_norm(v) if k == "data" else v) for k, v in pp.items() if k != "id"}
                return {"data": [{"id": x.get("id"), "updated_at": x.get("updated_at")} for x in p], "error": None}
            if op == "upsert" and isinstance(p, list):
                for pp in p:
                    row = dict(self.rows.get(pp.get("id")) or {})
                    for k, v in pp.items():
                        if k != "id":
                            row[k] = jsonb_norm(v) if k == "data" else v
                    self.rows[pp.get("id")] = row
                return {"data": None, "error": None}
            if op == "upsert":
                row = dict(self.rows.get(p.get("id")) or {})
                for k, v in p.items():
                    if k != "id":
                        row[k] = jsonb_norm(v) if k == "data" else v
                self.rows[p.get("id")] = row
                return {"data": None, "error": None}
            if op == "update":                        # (§8-318) 앱은 «읽은 그대로일 때만» 고친다(eq id · eq updated_at) → 맞은 줄의 id 만 돌려준다. 그 사이 바뀌었으면 빈 목록
                hit = [rid for rid, row in self.rows.items() if self.match(rid, row, f)]
                for rid in hit:
                    for k, v in p.items():
                        self.rows[rid][k] = jsonb_norm(v) if k == "data" else v
                if kind == "push" and hit:
                    self.pushes.append((time.time() - self.t0, b.get("dev", "?"), [str(x) for x in hit]))
                return {"data": [{"id": x, "updated_at": self.rows[x].get("updated_at")} for x in hit], "error": None}
            if op == "delete":
                for rid in [r for r, row in self.rows.items() if self.match(r, row, f)]:
                    del self.rows[rid]
                return {"data": None, "error": None}
            want = [c.strip() for c in cols.split(",")] if cols != "*" else None
            out = []
            for rid, row in self.rows.items():
                if self.match(rid, row, f):
                    full = dict(row)
                    full["id"] = rid
                    out.append({k: full.get(k) for k in want} if want else full)
            if kind == "pull":
                self.pulls.append((time.time() - self.t0, b.get("dev", "?"), [str(o.get("id")) for o in out]))
            return {"data": (out[0] if out else None) if b.get("single") else out, "error": None}

    def rows_pushed(self, since, dev=None):
        with self.lock:
            return sorted(set(x for t, d, ids in self.pushes if t >= since and (dev is None or d == dev) for x in ids))

    def rows_pulled(self, since, dev=None):
        with self.lock:
            return sorted(set(x for t, d, ids in self.pulls if t >= since and (dev is None or d == dev) for x in ids))

    def count(self, kind, since, dev=None):
        with self.lock:
            return len([1 for t, d, k in self.log if k == kind and t >= since and (dev is None or d == dev)])

    def now(self):
        return time.time() - self.t0


def serve(cloud):
    class H(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, *a):
            pass

        def out(self, code, body, ctype="application/json; charset=utf-8", extra=None):
            if isinstance(body, (dict, list)):
                body = json.dumps(body, ensure_ascii=False).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            for k, v in (extra or {}).items():
                self.send_header(k, v)
            self.end_headers()
            try:
                self.wfile.write(body)
            except Exception:
                pass

        def do_HEAD(self):
            self.send_response(200)
            self.send_header("Content-Length", "0")
            self.end_headers()

        def do_POST(self):
            n = int(self.headers.get("Content-Length") or 0)
            raw = self.rfile.read(n) if n else b""
            try:
                body = json.loads(raw.decode("utf-8"))
            except Exception:
                body = {}
            self.out(200, cloud.handle(body))

        def do_GET(self):
            path = self.path.split("?")[0]
            if path == "/vendor-supabase-2.49.4.js":
                self.out(200, FAKE_LIB.encode("utf-8"), CT[".js"])
                return
            if path == "/sw.js":
                self.out(404, b"no", "text/plain")
                return
            fp = INDEX if path in ("/", "/index.html") else os.path.join(REPO, path.lstrip("/").replace("/", os.sep))
            if not os.path.isfile(fp):
                self.out(404, b"not found", "text/plain")
                return
            data = open(fp, "rb").read()
            ext = os.path.splitext(fp)[1].lower()
            rng = self.headers.get("Range")
            if rng and rng.startswith("bytes="):
                a, b = rng[6:].split("-")
                a = int(a or 0)
                b = int(b) if b else len(data) - 1
                part = data[a:b + 1]
                self.out(206, part, CT.get(ext, "application/octet-stream"),
                         {"Content-Range": "bytes %d-%d/%d" % (a, a + len(part) - 1, len(data))})
                return
            self.out(200, data, CT.get(ext, "application/octet-stream"))

    httpd = ThreadingHTTPServer(("127.0.0.1", 0), H)
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


def seed():
    studs = [{"id": "s%d" % i, "name": "학생%d" % i, "school": "검사고",
              "intake": {"parentContact": "010-0000-%04d" % (1000 + i)}} for i in range(1, 7)]
    sch = {"days": ["월", "화", "수", "목", "금", "토", "일"], "start": "20:00", "end": "22:00"}
    recs = [{"id": "r%d" % i, "classId": "C1", "studentId": "s%d" % (1 + i % 3), "date": "2026.09.%02d" % (1 + i), "lesson": "1. 검사 수업 %d" % i,
             "attendance": "출석", "homework": "완료", "editT": 1758000000000 + i} for i in range(6)]
    return {"classes": [{"id": "C1", "name": "검사 1반", "owner": "Dana", "students": studs[:3], "schedule": sch},
                        {"id": "C2", "name": "검사 2반", "owner": "Joey", "students": studs[3:], "schedule": sch}],
            "records": recs, "exams": [], "counsels": [], "checkins": {}, "kioskPin": "0000"}


def device(br, port, label, data, kiosk):
    ctx = br.new_context(viewport=({"width": 1080, "height": 1920} if kiosk else {"width": 1440, "height": 900}),
                         service_workers="block")
    ls = {"__DEV": label, "his-user-v1": "관리자", "__cloud_at": SEED_TS, "__his_remember": "1",
          "sb-test-auth-token": json.dumps({"user": {"email": "benjamin@his.kr", "user_metadata": {}}}),
          "his-sys-v4": json.dumps(data, ensure_ascii=False)}
    if kiosk:
        ls["__his_kiosk"] = "1"
    ctx.add_init_script("(function(){try{if(localStorage.getItem('__seeded')==='1')return;var m=%s;for(var k in m){localStorage.setItem(k,m[k]);}localStorage.setItem('__seeded','1');}catch(e){}})();"
                        % json.dumps(ls, ensure_ascii=False))
    host = "127.0.0.1:%d" % port

    def route(r):
        u = r.request.url
        if host in u or u.startswith("data:") or u.startswith("blob:"):
            r.continue_()
        elif "unpkg.com/react" in u:
            r.continue_()                      # 앱이 React 를 여기서 받는다(이것만 실제로 나감)
        else:
            r.fulfill(status=200, body="", content_type=("text/css" if (".css" in u or "css2" in u) else "text/javascript"))

    ctx.route("**/*", route)
    pg = ctx.new_page()
    pg._errs = []
    pg.on("pageerror", lambda e: pg._errs.append(str(e)[:200]))
    pg.goto("http://%s/" % host, wait_until="domcontentloaded")
    return ctx, pg


def until(pg, js, timeout):
    t = time.time() + timeout
    while time.time() < t:
        try:
            if pg.evaluate(js):
                return True
        except Exception:
            pass
        pg.wait_for_timeout(500)
    return False


def spin(pages, secs):
    t = time.time() + secs
    while time.time() < t:
        for pg in pages:
            pg.wait_for_timeout(250)


def main():
    cloud = Cloud()
    data = seed()
    cloud.rows["main"] = {"data": jsonb_norm(data), "updated_at": SEED_TS, "client_id": "seed"}
    httpd = serve(cloud)
    port = httpd.server_address[1]
    res = []

    def ck(name, ok, extra=""):
        res.append(ok)
        print("  %s  %s%s" % ("OK " if ok else "실패", name, (" — " + str(extra)) if extra != "" else ""))

    print("=" * 62)
    print(" 동기화 폭주 검사 — 가만히 둔 기기 두 대 (가짜 클라우드)")
    print("=" * 62)
    with sync_playwright() as p:
        br = p.chromium.launch()
        ca, a = device(br, port, "PC", data, False)
        cb, b = device(br, port, "KIOSK", data, True)
        booted = True
        for pg in (a, b):
            if not until(pg, "() => { var g=document.getElementById('cloud-gate'); return !!document.querySelector('.sc-host') && (!g || g.style.display==='none'); }", 70):
                booted = False
        if not booted:
            print("  앱이 뜨지 않았습니다 — 인터넷(React 받기)을 확인하세요.", (a._errs + b._errs)[:2])
            br.close()
            return 2
        for pg in (a, b):
            until(pg, FIBER, 15)
            # 하루 한 번 만드는 «오늘 알림 제외 명부»가 생길 때까지(켠 뒤 30초쯤)
            until(pg, "() => { const L=window.__L; return !!(L && ((L.state.data.alertBlock||{})[L.today()])); }", 55)
        # 부팅 때의 쓰기가 가라앉을 때까지: 16초 동안 보내기가 없으면 시작
        last_n, last_t, cap = -1, time.time(), time.time() + 100
        while time.time() < cap:
            n = cloud.count("push", 0)
            if n != last_n:
                last_n, last_t = n, time.time()
            if time.time() - last_t >= 16:
                break
            spin([a, b], 1)
        t0 = cloud.now()
        spin([a, b], 40)
        ck("가만히 40초 — 전체 보내기 0번", cloud.count("push", t0) == 0, "%d번" % cloud.count("push", t0))
        ck("가만히 40초 — 전체 받기 0번", cloud.count("pull", t0) == 0, "%d번" % cloud.count("pull", t0))
        ck("작은 확인(날짜 도장)은 계속 함", cloud.count("check", t0) >= 4, "%d번" % cloud.count("check", t0))
        t1 = cloud.now()
        a.evaluate("() => window.__L.setKioskNote('폭주 검사 문구')")
        got = until(b, "() => (window.__L && window.__L.state.data.kioskNote) === '폭주 검사 문구'", 35)
        ck("PC 에서 고친 것이 키오스크 화면에 뜸", got, "%.0f초" % (cloud.now() - t1))
        spin([a, b], 30)
        ck("보내기는 고친 기기 1번뿐", cloud.count("push", t1, "PC") == 1 and cloud.count("push", t1, "KIOSK") == 0,
           "PC %d · 키오스크 %d" % (cloud.count("push", t1, "PC"), cloud.count("push", t1, "KIOSK")))
        ck("받은 기기는 전체 받기 1번", cloud.count("pull", t1, "KIOSK") == 1, "%d번" % cloud.count("pull", t1, "KIOSK"))
        t2 = cloud.now()
        spin([a, b], 26)
        ck("그 뒤 다시 조용함", cloud.count("push", t2) == 0 and cloud.count("pull", t2) == 0,
           "보내기 %d · 받기 %d" % (cloud.count("push", t2), cloud.count("pull", t2)))
        # 고치는 동안은 모아서 올린다(2026-10-20 Disk IO 경고 — 예전엔 3초마다 고치면 3초마다 통째로 올렸다)
        t3 = cloud.now()
        for i in range(15):
            a.evaluate("(t) => window.__L.setKioskNote(t)", "연속 %d" % (i + 1))
            spin([a, b], 3)
        n3 = cloud.count("push", t3, "PC")
        t4 = cloud.now()
        got3 = until(b, "() => (window.__L && window.__L.state.data.kioskNote) === '연속 15'", 45)
        ck("3초마다 15번 고쳐도 전체 보내기는 20초에 한 번꼴", n3 <= 4, "%d번(예전 15번)" % n3)
        ck("마지막으로 고친 것이 키오스크에 뜸", got3, "멈춘 뒤 %.0f초" % (cloud.now() - t4))
        # 줄 나누기(v33.369~) — 한 칸을 고치면 그 칸이 든 줄만 올린다(예전엔 main 통째)
        split9 = any(str(k).startswith("pt-") for k in cloud.rows)
        if split9:
            md9 = (cloud.rows.get("main") or {}).get("data") or {}
            ck("클라우드가 main + pt-… 줄로 나뉨 · main 에 일지 기록 없음", ("records" not in md9) and any(str(k).startswith("pt-rec-") for k in cloud.rows),
               "%d줄" % len([k for k in cloud.rows if k == "main" or str(k).startswith("pt-")]))
            t5 = cloud.now()
            a.evaluate("() => { const L=window.__L; L.openBulkFor('C1'); return 1; }")
            spin([a, b], 2)
            a.evaluate("() => { window.__L.setBulk('s1', 'comment', '줄 나누기 검사 ' + Date.now()); return 1; }")
            spin([a, b], 22)
            pr = cloud.rows_pushed(t5, "PC")
            ck("일지 임시 입력 한 칸 → pt-draft 줄만 올림(main 은 안 씀)", pr == ["pt-draft"], pr)
            pl = cloud.rows_pulled(t5, "KIOSK")
            ck("받는 기기도 그 줄만 받음", pl == ["pt-draft"], pl)
            # (§8-S4) 알림톡 서버(noshow-alert)는 main 의 «오늘» 것만 읽는다 — 줄 규칙을 바꿔도 오늘 등원·오늘 결석 예정은 main 에 남아야
            td = time.strftime("%Y.%m.%d")
            tc = time.strftime("%Y.%m.%d", time.localtime(time.time() - 5 * 3600))   # 앱의 등원 날짜(_ckDate) — 새벽 5시 전은 전날(밤 반 하원이 자정을 넘김)
            b.evaluate("() => { window.__L.doCheckin('C1', 's2', 'in'); return 1; }")
            a.evaluate("(td) => { const L=window.__L; L.setState((s) => { const dd = __hisCloneData(s.data); dd.noShowExcused = Object.assign({}, dd.noShowExcused || {});"
                       " dd.noShowExcused['s3|' + td] = { reason: '검사', t: Date.now() }; L.persist(dd); return { data: dd }; }); return 1; }", td)
            t6 = time.time() + 50
            ok6 = False
            while time.time() < t6 and not ok6:
                spin([a, b], 2)
                md6 = (cloud.rows.get("main") or {}).get("data") or {}
                ok6 = bool(((md6.get("checkins") or {}).get("s2|" + tc) or {}).get("in")) and ("s3|" + td) in (md6.get("noShowExcused") or {})
            ck("오늘 등원 · 오늘 결석 예정은 main 에(알림톡 서버가 읽는 곳)", ok6,
               "main 등원 %s(%s) · 결석 예정 %s" % (("s2|" + tc) in (md6.get("checkins") or {}), tc, ("s3|" + td) in (md6.get("noShowExcused") or {})))
        else:
            print("  (이 판은 줄을 나누지 않습니다 — 줄 나누기 항목은 건너뜀)")
        ck("JS 오류 없음", not (a._errs + b._errs), (a._errs + b._errs)[:2])
        br.close()
    httpd.shutdown()
    print("-" * 62)
    if all(res):
        print("  %d항목 전부 통과" % len(res))
        return 0
    print("  실패 %d건 — 기기끼리 다시 주고받고 있을 수 있습니다. CLAUDE.md 맨 끝 §8-S1 을 보세요." % res.count(False))
    return 1


if __name__ == "__main__":
    sys.exit(main())
