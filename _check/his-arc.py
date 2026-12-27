# -*- coding: utf-8 -*-
"""지난 달 조각 검사 (his-arc) — 크롬에서. 진짜 관문 · 진짜 앱 · 가짜 클라우드(his-storm).

    py _check/his-arc.py --base <바탕 index.html>              # 모두(B1~B18)
    py _check/his-arc.py --base <…> --only B4,B6                  # 고른 것만(하나가 1분 안팎 — 갈라 돌릴 것)
    py _check/his-arc.py --base <…> --index <파일>                # 다른 판

크롬 없는 시험(글자 하나까지 · 쓰다 꺼짐 모든 자리 · 옛 판 · 깨짐 · 가득 참 · 지우기 · 시간)은 _check/arc_tests.js(node). 기록: CLAUDE.md §8-287.
§8-318 부터 운영이 켜져 있다(ARC_ON = 1 · 기기마다 7일 뒤, 가득 차면 바로). 여기서는 기다림만 줄인 «켠 판»과 «끈 판»(ARC_ON = 0)을 임시 파일로 만든다. 자료는 모두 지어낸 것. 실제 클라우드에는 아무것도 보내지 않는다.
B10 의 나머지(his-sync · his-storm 을 조각 꼴 기기로)는 그 스크립트를 --index <켠 판> 으로 따로 돌린다.
"""
import copy, importlib.util, json, os, random, shutil, sys, tempfile, time
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
_sp = importlib.util.spec_from_file_location("his_store", os.path.join(HERE, "his-store.py"))
SO = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(SO)
ST = SO.ST
arg = lambda n, d=None: sys.argv[sys.argv.index(n) + 1] if n in sys.argv else d
NEW, BASE, ONLY = ST.INDEX, arg("--base"), [x for x in (arg("--only", "") or "").split(",") if x]
DK, MARK, R0, R3, T0 = "his-sys-v4", "his-sys-v4~on", "__his_rows", "__his_rows3", "__his_arc_t0"
OLD = str(int((time.time() - 8 * 86400) * 1000))

# «N번째 저장 연산에서 멈춤» — 그 뒤의 저장은 모두 안 됨(탭이 그 자리에서 죽은 것과 같음)
CUT_JS = r"""(function(){ try { var P = Storage.prototype, S = P.setItem, R = P.removeItem, G = P.getItem; window.__ops = 0; window.__raw = function(k){ return G.call(localStorage, k); }; window.__rawSet = function(k, v){ return S.call(localStorage, k, v); };
  function hit(me){ if (me !== window.localStorage) return; if (window.__dead) throw new Error('cut'); window.__ops++; if (window.__cutAt && window.__ops >= window.__cutAt){ window.__dead = 1; throw new Error('cut'); } }
  P.setItem = function(k, v){ hit(this); return S.call(this, k, v); }; P.removeItem = function(k){ hit(this); return R.call(this, k); }; } catch (e) {} })();"""
KEYS = "() => { var o = {}; for (var i = 0; i < localStorage.length; i++){ var k = localStorage.key(i); o[k] = window.__raw(k); } return o; }"
FULL = "() => localStorage.getItem('his-sys-v4')"


def months(n):
    y, m = time.localtime()[:2]
    out = []
    for _ in range(n):
        out.append((y, m)); m -= 1
        if not m:
            y, m = y - 1, 12
    return out[::-1]


def seed(n=6, big=False):
    r = random.Random(4); d = ST.seed(); d["records"] = []; d["examSets"] = []; d["noShowExcused"] = {}
    word = lambda k: " ".join("".join(chr(r.randrange(0xAC00, 0xD7A4)) for _ in range(r.randint(2, 4))) for _ in range(k))
    for y, m in months(n):
        for day in range(1, 27, 2 if big else 5):
            dt = "%04d.%02d.%02d" % (y, m, day); base = int(time.mktime((y, m, day, 20, 0, 0, 0, 0, -1)) * 1000)
            for i in range(1, 7):
                d["records"].append({"id": "r%s%d" % (dt, i), "classId": "C1" if i < 4 else "C2", "studentId": "s%d" % i, "date": dt, "lesson": word(60 if big else 25), "attendance": "출석", "homework": "완료", "comment": "", "editT": base + i})
                d["checkins"]["s%d|%s" % (i, dt)] = {"in": "16:0%d" % i, "out": "20:00", "t": base}
                d["noShowExcused"]["s%d|%s" % (i, dt)] = {"v": 1, "reason": word(3), "by": "관리자", "t": base}
        d["examSets"].append({"id": "es%d%02d" % (y, m), "name": "%d월 검사" % m, "date": "%04d.%02d.10" % (y, m), "questions": [{"no": q, "key": 1 + q % 5, "pt": 2} for q in range(1, 46)],
                              "submissions": {"s%d" % i: {"answers": {str(q): r.randint(1, 5) for q in range(1, 46)}, "t": 1, "score": 50} for i in range(1, 7)}, "createdT": 1, "keyT": 2})
    return d


def make(src, dst, on):
    t = open(src, encoding="utf-8", newline="").read()
    assert t.count("var ARC_ON = 1,") == 1, "ARC_ON 자리를 못 찾음"
    if not on:
        open(dst, "w", encoding="utf-8", newline="").write(t.replace("var ARC_ON = 1,", "var ARC_ON = 0,")); return
    t = t.replace("ARC_MIN = 4000", "ARC_MIN = 300")
    # 켠 뒤 30초를 기다리지 않게(시험만)
    assert t.count("soon(30000);") == 1
    open(dst, "w", encoding="utf-8", newline="").write(t.replace("soon(30000);", "soon(4000);"))


def main():
    if not BASE:
        print("--base <바탕 index.html> 가 필요합니다"); return 2
    tmp = tempfile.mkdtemp(prefix="hisarc"); ON, OFF = os.path.join(tmp, "on.html"), os.path.join(tmp, "off.html"); make(NEW, ON, 1); make(NEW, OFF, 0)
    res = []

    def ck(name, ok, extra=""):
        res.append(bool(ok)); print("  %s  %s%s" % ("OK " if ok else "실패", name, (" — " + str(extra)[:300]) if extra != "" else ""), flush=True)

    class W:
        """가짜 클라우드 하나 + 기기들"""
        def __init__(self, br, data):
            self.br, self.data, self.cl, self.ctxs = br, data, ST.Cloud(), []
            self.cl.rows["main"] = {"data": ST.jsonb_norm(copy.deepcopy(data)), "updated_at": ST.SEED_TS, "client_id": "seed"}
            self.h = ST.serve(self.cl); self.port = self.h.server_address[1]

        def dev(self, idx, label="PC", old=True, wait=True, cut=True):
            ST.INDEX = idx
            c, p = SO.device(self.br, self.port, label, self.data, {T0: OLD} if old else {})
            if cut:
                c.add_init_script(CUT_JS)
            self.ctxs.append(c); SO.boot(p); p.reload(wait_until="domcontentloaded"); SO.boot(p)
            if wait and old and idx == ON:
                ST.until(p, "() => window.__raw('%s') !== null && window.__raw('%s') !== null" % (MARK, R3), 90)
            return c, p

        def go(self, p, idx):
            ST.INDEX = idx; p.goto("http://127.0.0.1:%d/" % self.port, wait_until="domcontentloaded"); return SO.boot(p)

        def all(self):
            o = {}
            for k, v in self.cl.rows.items():
                if k == "main" or str(k).startswith("pt-"):
                    for n, x in ((v or {}).get("data") or {}).items():
                        o[n] = (o.get(n, []) + x) if isinstance(x, list) else (dict(o.get(n) or {}, **x) if isinstance(x, dict) else x)
            return o

        def n(self):
            o = self.all(); return len({x["id"] for x in o.get("records", [])}), len({x["id"] for x in o.get("examSets", [])}), len(o.get("checkins", {})), len(o.get("noShowExcused", {}))

        def end(self):
            for c in self.ctxs:
                try:
                    c.close()
                except Exception:
                    pass
            self.h.shutdown()

    full_n = lambda p: len(json.loads(p.evaluate(FULL) or "{}").get("records") or [])
    note = lambda p, t: p.evaluate("(t) => { window.__L.setKioskNote(t); return 1; }", t)
    edit = lambda p, dt, t: p.evaluate("(v) => { window.__L.setState((s) => { const d = __hisCloneData(s.data); const r = d.records.find((x) => x.date === v[0]); r.comment = v[1]; r.editT = Date.now(); window.__L.persist(d); return { data: d }; }); return 1; }", [dt, t])
    quiet = lambda w, p, s=22: ST.spin([p], s)
    arc = lambda p: p.evaluate("(m) => window.__raw(m) !== null && /[ \\t\\r\\n]{24}$/.test(window.__raw('his-sys-v4') || '')", MARK)

    def B1(br):
        w = W(br, seed(14, True)); _, a = w.dev(ON); _, b = w.dev(BASE, "OLD")
        note(a, "가"); quiet(w, a, 16); quiet(w, b, 16); x, y = a.evaluate(FULL), b.evaluate(FULL)
        ck("B1 조각 꼴 전체 글 = JSON.stringify(화면 자료)", arc(a) and a.evaluate("() => JSON.stringify(JSON.parse(localStorage.getItem('his-sys-v4'))) === localStorage.getItem('his-sys-v4')"), "%dK · 저장소 %dK" % (len(x) // 1000, a.evaluate("() => window.__raw('his-sys-v4').length") // 1000))
        ck("B1 옛 판 기기와 값이 같음(일지 · 세트 · 등하원)", all(json.dumps(json.loads(x).get(k), sort_keys=True) == json.dumps(json.loads(y).get(k), sort_keys=True) for k in ("examSets", "checkins", "classes")) and {json.dumps(r, sort_keys=True) for r in json.loads(x)["records"]} == {json.dumps(r, sort_keys=True) for r in json.loads(y)["records"]}); w.end()

    def B2(br):
        w = W(br, seed()); _, a = w.dev(ON, old=False); quiet(w, a, 25); k = a.evaluate(KEYS)
        ck("B2 켠 지 7일 전 — 조각 · 표식 없음, t0 만", MARK not in k and R3 not in k and T0 in k and not [x for x in k if x.startswith(DK + "~")]); w.end()

    def B3(br):
        w = W(br, seed()); _, a = w.dev(ON, wait=False); quiet(w, a, 30); k = a.evaluate(KEYS); t = w.cl.now(); quiet(w, a, 20)
        ck("B3 조각이 생기고 옛 기록 없음 · 새 기록 있음", MARK in k and R0 not in k and R3 in k and any(x.startswith(DK + "~r~") for x in k), len([x for x in k if x.startswith(DK + "~")]))
        ck("B3 보내기 · 받기 0", w.cl.count("push", t) == 0 and w.cl.count("pull", t) == 0); w.end()

    def B4(br):
        lo, n0, bad = None, None, []
        for i in (1, 2, 3, 5, 8, 13):
            for how in ("save", "make"):
                w = W(br, seed()); c, a = w.dev(ON, wait=(how == "save")); n0 = w.n()
                a.evaluate("(i) => { window.__cutAt = window.__ops + i; }", i)
                if how == "save":
                    try:
                        edit(a, "%04d.%02d.01" % months(6)[1], "자르기")
                    except Exception:
                        pass
                a.wait_for_timeout(6000); p2 = c.new_page(); a.close(); w.go(p2, ON); quiet(w, p2, 15)
                if full_n(p2) != n0[0] or w.n()[0] != n0[0]:
                    bad.append((how, i, full_n(p2), w.n()))
                w.end()
        ck("B4 저장 · 만들기 도중 닫힘 12번 — 일지 수 그대로", not bad, bad or n0)

    def B5(br, second=None, name="B5 새 탭 둘"):
        w = W(br, seed()); n0 = None; c, a = w.dev(ON); n0 = w.n(); ST.INDEX = second or ON; b = c.new_page(); b.goto("http://127.0.0.1:%d/" % w.port, wait_until="domcontentloaded"); SO.boot(b); low = n0
        for i in range(4):
            note(a, "a%d" % i); edit(b, "%04d.%02d.01" % months(6)[5], "b%d" % i)
            for _ in range(6):
                ST.spin([a, b], 1); low = tuple(map(min, low, w.n()))
        ST.spin([a, b], 26); ck(name + " — 클라우드 줄 수가 한 번도 안 줆", low == n0, "%s → 가장 적을 때 %s" % (n0, low)); ck(name + " — 두 탭 일지 수 같음", full_n(a) == full_n(b) == n0[0], (full_n(a), full_n(b))); return w, a, b

    def B5_(br):
        B5(br)[0].end()

    def B6(br):
        w, a, b = B5(br, BASE, "B6 옛 탭 + 새 탭"); a.evaluate(FULL); ck("B6 새 탭이 글 꼴로 돌아감", a.evaluate("(m) => window.__raw(m) === null", MARK)); w.end()

    def B7(br):
        w = W(br, seed()); _, a = w.dev(ON); n0 = w.n(); seen = []
        for idx in (BASE, ON, OFF, ON, BASE, NEW):
            w.go(a, idx); quiet(w, a, 14); seen.append((full_n(a), w.n() == n0, a.evaluate("() => window.__L.state.data.classes.length")))
        ck("B7 옛 판 ↔ 새 판 — 화면 · 클라우드 그대로", all(x == (n0[0], True, 2) for x in seen), seen); w.end()

    def B8(br):
        out = []
        for nm, js in (("전부", "k => true"), ("조각만", "k => /^his-sys-v4~[recn]~/.test(k)"), ("본 칸만", "k => k === 'his-sys-v4'"), ("목차만", "k => k.indexOf('his-sys-v4~i~') === 0"), ("기록만 남김", "k => k !== '__his_rows3' && k !== '__seeded'")):
            w = W(br, seed()); _, a = w.dev(ON); n0 = w.n()
            a.evaluate("(s) => { var f = eval(s); var ks = []; for (var i = 0; i < localStorage.length; i++) ks.push(localStorage.key(i)); ks.forEach(k => { if (f(k) && !/^(__seeded|__DEV|sb-|his-user|__cloud_at|__his_remember)/.test(k)) Storage.prototype.removeItem.call(localStorage, k); }); }", js)
            w.go(a, ON); quiet(w, a, 20); out.append((nm, w.n() == n0, full_n(a) == n0[0])); w.end()
        ck("B8 저장소가 비워진 기기 — 클라우드 그대로 · 최신 값으로 뜸", all(x[1] and x[2] for x in out), out)

    def B9(br):
        w = W(br, seed(8, True)); _, a = w.dev(ON, wait=False); n0 = w.n()
        a.evaluate("() => sessionStorage.setItem('__cap', String(window.__lsUsed() + 400))"); edit(a, "%04d.%02d.01" % months(6)[5], "가득 " + "참" * 900); ST.until(a, "() => window.__raw('%s') !== null" % MARK, 60); quiet(w, a, 22)
        ck("B9 가득 참 — 조각으로 들어감 · 올라감 · 안 줆", arc(a) and "가득 참참" in a.evaluate(FULL) and any(str(r.get("comment", "")).startswith("가득") for r in w.all()["records"]) and w.n() == n0, (w.n(), a._errs[:2]))
        a.evaluate("() => sessionStorage.setItem('__cap', '3000')"); note(a, "아주 가득"); quiet(w, a, 22); ck("B9 끝내 안 들어감 — 메모리로 뜨고 올라감 · 안 줆", w.all().get("kioskNote") == "아주 가득" and w.n() == n0 and full_n(a) == n0[0]); w.end()

    def B10(br):
        r = {}
        for nm, idx in (("바탕", BASE), ("이 판", NEW), ("켠 판", ON)):
            w = W(br, seed()); _, a = w.dev(idx); _, b = w.dev(idx, "B")
            for _i in range(30):   # 부팅 뒤 남은 올리기 · 받기가 섞이면 바탕도 2 ~ 3번을 오간다 — 28초 조용해진 다음에 잰다
                ST.spin([a, b], 5); q = w.cl.now() - 28
                if q > 0 and not w.cl.count("push", q) and not w.cl.count("pull", q):
                    break
            t = w.cl.now(); note(a, "둘"); ST.spin([a, b], 34)
            # (§8-318) 줄마다 «읽은 그대로일 때만» 고치므로 요청은 올린 줄 수만큼 나간다 → 요청 수가 아니라 올린 줄로 견준다
            r[nm] = (sorted(y for x in w.cl.pushes if x[0] >= t for y in x[2]), w.cl.count("pull", t), b.evaluate("() => window.__L.state.data.kioskNote")); w.end()
        ck("B10 두 기기 — 올린 줄 · 받기 수가 바탕과 같음", r["바탕"] == r["이 판"] == r["켠 판"] and r["켠 판"][2] == "둘", r)

    def B11(br):
        out = []
        for _i in range(4):   # 조각 이름이 겹치면(같은 달 · 같은 순간) 가끔만 떨어졌다 — 네 번
            w = W(br, seed()); _, a = w.dev(ON); x = a.evaluate(FULL); a.evaluate("() => { localStorage.setItem('sb-test-auth-token', JSON.stringify({ user: { email: 'dana@his.kr', user_metadata: {} } })); }"); w.go(a, ON); quiet(w, a, 12)
            out.append((arc(a), full_n(a) == len(json.loads(x)["records"]))); w.end()
        ck("B11 로그인 표를 바꾸고 다시 열기 — 조각 · 값 그대로(네 번)", all(p and q for p, q in out), out)

    def B12(br):
        w = W(br, seed()); _, a = w.dev(ON); t = w.cl.now(); ym = "%04d-%02d" % months(6)[1]; edit(a, ym.replace("-", ".") + ".01", "지난 달 고침"); quiet(w, a, 26); up = [x for x in w.cl.rows_pushed(t) if x.startswith(("pt-rec", "pt-es", "pt-ck", "pt-old"))]
        ck("B12 지난 달을 고치면 그 달 줄만 올라감", up == ["pt-rec-" + ym], up); w.end()

    def B13(br):
        out = {}
        for nm, idx in (("바탕", BASE), ("켠 판", ON)):
            w = W(br, seed()); _, a = w.dev(idx); a.on("dialog", lambda d: d.accept()); snap = a.evaluate(FULL); a.evaluate("() => { window.confirm = () => true; window.__L.removeStudent('C1', 's2'); return 1; }"); quiet(w, a, 24)
            gone = not any(s["id"] == "s2" for c in w.all()["classes"] for s in c["students"]); a.evaluate("(t) => { const d = JSON.parse(t); window.__L.setState({ data: d }); window.__L.persist(d); return 1; }", snap); quiet(w, a, 24); out[nm] = (gone, w.n(), len(json.loads(snap)["records"])); w.end()
        ck("B13 학생 삭제 · 백업 값 되살리기 — 바탕과 같음", out["바탕"] == out["켠 판"] and out["켠 판"][0], out)

    def B14(br):
        w = W(br, seed()); _, a = w.dev(NEW, old=False); n0 = w.n()
        a.evaluate("() => { var d = JSON.parse(localStorage.getItem('his-sys-v4')); d.records = []; window.__rawSet('his-sys-v4', JSON.stringify(d)); }"); w.go(a, NEW); quiet(w, a, 20)
        ck("B14 모자란 값으로 열어도 빈 줄이 안 올라가고 되돌아옴", w.n() == n0 and full_n(a) == n0[0], (n0, w.n()))
        ym = "%04d.%02d" % months(6)[1]; a.evaluate("(m) => { window.__L.setState((s) => { const d = __hisCloneData(s.data); d.records = d.records.filter((r) => r.date.indexOf(m) !== 0); window.__L.persist(d); return { data: d }; }); return 1; }", ym); quiet(w, a, 40)
        ck("B14 한 달 일지를 진짜로 다 지우면 올라감(기기 하나)", not any(r["date"].startswith(ym) for r in w.all()["records"]) and full_n(a) < n0[0], w.n()); w.end()

    def B15(br):
        r = {}
        for nm, idx in (("바탕", BASE), ("이 판", NEW), ("켠 판", ON)):
            bad = 0
            for i in (1, 2, 3, 4, 5):
                w = W(br, seed()); c, a = w.dev(idx); rid = sorted(k for k in w.cl.rows if str(k).startswith("pt-rec"))[1]; row = copy.deepcopy(w.cl.rows[rid]); row["data"]["records"][0].update(comment="다른 기기", editT=int(time.time() * 1000)); row["updated_at"] = str(int(time.time() * 1000)); w.cl.rows[rid] = row
                a.evaluate("(i) => { window.__cutAt = window.__ops + i; }", i); a.wait_for_timeout(16000); p2 = c.new_page(); a.close(); w.go(p2, idx); quiet(w, p2, 16)
                bad += 0 if any(x.get("comment") == "다른 기기" for x in w.all()["records"]) else 1; w.end()
            r[nm] = bad
        ck("B15 받아 쓰는 도중 닫혀도 다른 기기의 고침이 남음(바탕은 져야 함)", r["이 판"] == 0 and r["켠 판"] == 0, r)

    def B16(br):
        w = W(br, seed(14, True)); _, a = w.dev(ON); used = a.evaluate("() => window.__lsUsed()"); n = a.evaluate("() => window.__L._storeBytes()")
        ck("B16 저장 공간 % 는 실제 저장소 글자 수로", abs(used - n) < 2000 and n < a.evaluate(FULL + "") .__len__(), (used, n)); w.end()

    def B17(br):
        """고친 것이 올라가기 전에 닫고 다시 엶 — 진짜 브라우저의 숨김 신호로 표식(__his_mine)이 남고, 다시 열면 바탕처럼 올라가고, 받기가 되풀이되지 않음"""
        ym = "%04d.%02d" % months(6)[1]; out = {}
        for nm, idx in (("바탕", BASE), ("이 판", NEW)):
            for what, js in (("줄임", "d.records.forEach((r) => { if (r.date.indexOf(m) === 0){ r.lesson = ''; r.comment = ''; r.nextPrep = ''; r.editT = Date.now(); } });"), ("지움", "d.records = d.records.filter((r) => r.date.indexOf(m) !== 0);")):
                w = W(br, seed()); c, a = w.dev(idx, old=False); quiet(w, a, 6);
                a.evaluate("(m) => { window.__L.setState((s) => { const d = __hisCloneData(s.data); " + js + " window.__L.persist(d); return { data: d }; }); return 1; }", ym); a.wait_for_timeout(200); p2 = c.new_page(); a.close()
                w.go(p2, idx); quiet(w, p2, 20); left = [x for x in w.all()["records"] if x["date"].startswith(ym) and (what == "지움" or x.get("lesson"))]; t1 = w.cl.now(); quiet(w, p2, 40)
                out[nm + " " + what] = (len(left), p2.evaluate("() => localStorage.getItem('__his_mine')"), len(w.cl.rows_pushed(t1))); w.end()
        ck("B17 올라가기 전에 닫고 다시 열어도 줄인 것 · 지운 것이 올라감 · 표식 치움", all(v[0] == 0 and v[1] is None for v in out.values()), out)

    def B18(br):
        """실제로 닫는 네 길 — 다 못 올린 채 닫힐 때 표식(__his_mine)이 정말 써지는가(다음 문서가 앱보다 먼저 읽어 봄), 다시 열면 지운 것이 되살아나지 않는가"""
        ym = "%04d.%02d" % months(6)[1]; out = {}
        for how in ("창 닫기", "새로 고침", "다른 주소로", "창째 닫기"):
            w = W(br, seed()); c, a = w.dev(NEW, old=False); quiet(w, a, 6)
            c.add_init_script("try { window.__mine0 = localStorage.getItem('__his_mine'); } catch (e) {}")
            a.on("dialog", lambda d: d.accept())
            a.evaluate("(m) => { window.__L.setState((s) => { const d = __hisCloneData(s.data); d.records = d.records.filter((r) => r.date.indexOf(m) !== 0); window.__L.persist(d); return { data: d }; }); return 1; }", ym); a.wait_for_timeout(200)
            n0 = sum(x["date"].startswith(ym) for x in w.all()["records"])
            if how == "창 닫기":
                p2 = c.new_page(); a.close(run_before_unload=True); p2.wait_for_timeout(800); shut = a.is_closed(); w.go(p2, NEW)
            elif how == "새로 고침":
                p2, shut = a, True; ST.INDEX = NEW; a.reload(wait_until="domcontentloaded"); SO.boot(a)
            elif how == "다른 주소로":
                p2, shut = a, True; a.goto("about:blank"); w.go(a, NEW)
            else:
                p2 = c.new_page(); a.close(); shut = a.is_closed(); w.go(p2, NEW)
            m0 = p2.evaluate("() => window.__mine0 || null"); quiet(w, p2, 20)
            left = sum(x["date"].startswith(ym) for x in w.all()["records"]); out[how] = (n0, bool(m0), left, p2.evaluate("() => localStorage.getItem('__his_mine')"), full_n(p2), shut); w.end()
        ck("B18 실제로 닫을 때 표식이 써지고 · 다시 열면 지운 것이 올라가고 · 표식은 치움", all(v[0] > 0 and v[1] and v[2] == 0 and v[3] is None and v[5] for v in out.values()), out)

    allb = [("B1", B1), ("B2", B2), ("B3", B3), ("B4", B4), ("B5", B5_), ("B6", B6), ("B7", B7), ("B8", B8), ("B9", B9), ("B10", B10), ("B11", B11), ("B12", B12), ("B13", B13), ("B14", B14), ("B15", B15), ("B16", B16), ("B17", B17), ("B18", B18)]
    try:
        with sync_playwright() as p:
            br = p.chromium.launch()
            for nm, f in allb:
                if ONLY and nm not in ONLY:
                    continue
                try:
                    f(br)
                except Exception as e:
                    ck(nm + " 도는 중 오류", False, repr(e)[:260])
            br.close()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("  %d항목 중 실패 %d건 — CLAUDE.md §8-287" % (len(res), res.count(False)))
    return 1 if res.count(False) else 0


if __name__ == "__main__":
    sys.exit(main())
