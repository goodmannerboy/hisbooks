# -*- coding: utf-8 -*-
"""휴대폰(아이폰 · 사파리 엔진) 저장 검사 (his-phone) — 저장 칸이 PC 의 절반(약 262만 자)인 기기에서 관리 앱을 연다.

    py _check/his-phone.py                    # 모두(P1~P8)
    py _check/his-phone.py --only P1,P2       # 고른 것만(하나가 1분 안팎 — 갈라 돌릴 것)
    py _check/his-phone.py --index <파일>     # 다른 판(고치기 전 판 비교용)

왜: 2026-12-28 원장님 휴대폰에서 «저장 공간이 가득 차서 이 기기에 저장하지 못했습니다». 사파리(WebKit)의 저장 칸은 2,621,440자라
학원 자료 전체(약 300만 자)가 못 들어간다 → 켤 때마다 저장 실패 · 빨간 띠 · 모든 줄을 다시 받음 · 휴대폰에 남은 옛 값이 클라우드를 되돌림.
기록: CLAUDE.md §8-318. 저장 칸 상한은 흉내가 아니라 WebKit 의 진짜 상한이다. 진짜 관문 · 진짜 앱 · 가짜 클라우드(his-storm). 자료는 모두 지어낸 것.

보는 것
  P1 처음 여는 휴대폰 — 띠 없음 · 이 기기에 들어감(조각) · 화면 자료 = 클라우드 · 다시 열면 받기 0
  P2 옛 값이 남은 휴대폰(이미 «가득 참»을 본 기기) — 여는 것만으로 클라우드의 새 값(도장 없는 칸)이 안 바뀜 · 휴대폰에만 있던 일지는 클라우드로
  P3 휴대폰에서 일지를 고침 — 저장됨 · 이 기기와 클라우드에 · 띠 없음 · 다시 열어도 그대로
  P4 압축이 안 되는 옛 아이폰 — 띠 없음 · «저장 중» 뒤 «저장됨»(클라우드에 올라간 때) · 클라우드에 있음
  P5 압축도 안 되고 인터넷도 끊김 — 8초 남짓 뒤에 빨간 띠(닫지 말라는 말 · 인터넷이 되는데 못 올리면 45초) · 이어지면 저절로 올라가고 띠가 사라짐
  P6 못 올린 채 닫은 휴대폰 — 이 기기에 들어간 마지막 글이면 다시 열 때 이 기기 값이 이긴다(지금과 같음)
  P7 저장 칸 크기 표시 — 아이폰은 2,560KB · 80% 노란 띠는 아이폰에 안 뜸
  P8 휴대폰 화면(390) — 띠가 안 뜬 첫 화면 · 오류 0
"""
import copy, importlib.util, json, os, random, sys, time
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
_sp = importlib.util.spec_from_file_location("his_store", os.path.join(HERE, "his-store.py"))
SO = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(SO)          # (his-store 가 --index 를 읽어 ST.INDEX 를 바꾼다)
ST = SO.ST
ONLY = [x for x in (sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else "").split(",") if x]
DK, MARK, R0, RV, R3, T0, MINE = "his-sys-v4", "his-sys-v4~on", "__his_rows", "__his_rows_v", "__his_rows3", "__his_arc_t0", "__his_mine"
CAP = 2621440

RAW_JS = r"""(function(){ try { var P = Storage.prototype, S = P.setItem, R = P.removeItem, G = P.getItem; window.__raw = function(k){ return G.call(localStorage, k); }; window.__rawSet = function(k, v){ return S.call(localStorage, k, v); }; window.__rawDel = function(k){ return R.call(localStorage, k); };
  window.__rawKeys = function(){ var o = {}; for (var i = 0; i < localStorage.length; i++){ var k = localStorage.key(i); o[k] = (G.call(localStorage, k) || '').length; } return o; };
  window.__bans = []; var iv = setInterval(function(){ try { var b = document.getElementById('__his_store_banner'); if (b){ var t = b.getAttribute('data-kind') + ' ' + b.textContent; if (window.__bans[window.__bans.length - 1] !== t) window.__bans.push(t); } } catch (e) {} }, 100); } catch (e) {} })();"""
NOZIP_JS = "try { delete window.CompressionStream; window.CompressionStream = undefined; } catch (e) {}"
FULL = "() => localStorage.getItem('his-sys-v4')"
SYNC = "() => String((window.__L.state || {})._syncText || '')"
NOTE = "(t) => { window.__L.setKioskNote(t); return 1; }"
EDIT = "(v) => { window.__L.setState((s) => { const d = __hisCloneData(s.data); const r = d.records.find((x) => x.id === v[0]); r.comment = v[1]; r.editT = Date.now(); window.__L.persist(d); return { data: d }; }); return 1; }"


def months(n):
    y, m = time.localtime()[:2]
    out = []
    for _ in range(n):
        out.append((y, m)); m -= 1
        if not m:
            y, m = y - 1, 12
    return out[::-1]


WORDS = None


def words(r, k):
    global WORDS
    if WORDS is None:
        q = random.Random(9); WORDS = ["".join(chr(q.randrange(0xAC00, 0xD7A4)) for _ in range(q.randint(1, 4))) for _ in range(1500)]
    return " ".join(WORDS[int(len(WORDS) * r.random() ** 2)] for _ in range(k))


def seed(total=3150000):
    """약 total 자 — 열네 달 일지(실제처럼 되풀이되는 말) · 도장 없는 칸 여럿"""
    r = random.Random(4); d = ST.seed(); d["records"] = []; d["examSets"] = []; d["noShowExcused"] = {}
    ms = months(14); days = [(y, m, k) for y, m in ms for k in range(1, 27)]; per = 6; k = max(20, int((total - 420000) / (len(days) * per) / 3.6))
    for y, m, day in days:
        dt = "%04d.%02d.%02d" % (y, m, day); base = int(time.mktime((y, m, day, 20, 0, 0, 0, 0, -1)) * 1000)
        for i in range(1, per + 1):
            d["records"].append({"id": "r%s%d" % (dt, i), "classId": "C1" if i < 4 else "C2", "studentId": "s%d" % i, "date": dt, "lesson": words(r, k), "attendance": "출석", "homework": "완료", "comment": "", "editT": base + i})
            d["checkins"]["s%d|%s" % (i, dt)] = {"in": "16:0%d" % i, "out": "20:00", "t": base}
    for y, m in ms:
        d["examSets"].append({"id": "es%d%02d" % (y, m), "name": "%d월 검사" % m, "date": "%04d.%02d.10" % (y, m), "questions": [{"no": q, "key": 1 + q % 5, "pt": 2} for q in range(1, 46)],
                              "submissions": {"s%d" % i: {"answers": {str(q): r.randint(1, 5) for q in range(1, 46)}, "t": 1, "score": 50} for i in range(1, 7)}, "createdT": 1, "keyT": 2})
    # 도장 없는 칸(두 쪽 값이 다르면 «이 기기 것»이 이기던 칸) — 클라우드의 지금 값
    c = d["classes"][0]; c["owner"] = "새담당"; c["makeups"] = [{"id": "mk1", "date": "2026.10.01", "note": "새 보강 말"}]
    d["profileComments"] = {"s1": "새 프로필"}; d["counsels"] = [{"id": "k1", "studentId": "s1", "date": "2026.10.01", "note": "새 상담 말"}]
    d["cash"] = [{"id": "h1", "amt": 900, "memo": "새 현금"}]; d["cashOpening"] = 9999; d["leftStudents"] = [{"id": "L1", "name": "퇴원생1", "memo": "새 메모"}]
    d["teacherCalendar"] = {"관리자": [{"id": "e1", "text": "새 일정", "date": "2026.10.05"}]}; d["testNames"] = {"a": "새 시험 이름"}
    return d


def stale(d):
    """석 달 전에 마지막으로 휴대폰에 들어간 값(그 뒤로는 못 씀)"""
    o = copy.deepcopy(d); cut = "%04d.%02d" % months(14)[-4]; o["records"] = [x for x in o["records"] if x["date"][:7] <= cut]
    c = o["classes"][0]; c["owner"] = "옛담당"; c["makeups"][0]["note"] = "옛 보강 말"; o["profileComments"]["s1"] = "옛 프로필"; o["counsels"][0]["note"] = "옛 상담 말"
    o["cash"][0].update(amt=100, memo="옛 현금"); o["cashOpening"] = 1000; o["leftStudents"][0]["memo"] = "옛 메모"; o["teacherCalendar"]["관리자"][0]["text"] = "옛 일정"; o["testNames"]["a"] = "옛 시험 이름"
    return o


class Cloud(ST.Cloud):
    """끊김을 켜고 끌 수 있는 가짜 클라우드"""
    fail = False

    def handle(self, b):
        return {"data": None, "error": {"message": "Failed to fetch"}} if self.fail else ST.Cloud.handle(self, b)


def main():
    res = []

    def ck(name, ok, extra=""):
        res.append(bool(ok)); print("  %s  %s%s" % ("OK " if ok else "실패", name, (" — " + str(extra)[:420]) if extra != "" else ""), flush=True)

    with sync_playwright() as p:
        br = p.webkit.launch()
        dev = dict(p.devices["iPhone 14"]); dev.pop("default_browser_type", None)

        class W:
            def __init__(self, data):
                self.cl = Cloud(); self.cl.rows["main"] = {"data": ST.jsonb_norm(copy.deepcopy(data)), "updated_at": ST.SEED_TS, "client_id": "seed"}
                self.h = ST.serve(self.cl); self.h.handle_error = lambda *a: None; self.port = self.h.server_address[1]; self.c = None

            def phone(self, ls=None, js=None):
                """휴대폰 하나(지어낸 원장 계정). ls = 이미 들어 있는 저장 칸"""
                self.c = br.new_context(service_workers="block", **dev); host = "127.0.0.1:%d" % self.port
                m = {"__DEV": "폰", "his-user-v1": "관리자", "__his_remember": "1", "sb-test-auth-token": json.dumps({"user": {"email": "benjamin@his.kr", "user_metadata": {}}})}
                m.update(ls or {}); self.c.add_init_script(RAW_JS)
                if js:
                    self.c.add_init_script(js)
                self.c.add_init_script("(function(){try{if(localStorage.getItem('__seeded')==='1')return;var m=%s;for(var k in m){localStorage.setItem(k,m[k]);}localStorage.setItem('__seeded','1');}catch(e){window.__seedErr=String(e);}})();" % json.dumps(m, ensure_ascii=False))

                def route(r):
                    u = r.request.url
                    if host in u or u.startswith("data:") or u.startswith("blob:") or "unpkg.com/react" in u:
                        r.continue_()
                    else:
                        r.fulfill(status=200, body="", content_type=("text/css" if (".css" in u or "css2" in u) else "text/javascript"))

                self.c.route("**/*", route); return self.open()

            def open(self):
                pg = self.c.new_page(); pg._errs = []; pg.on("pageerror", lambda e: pg._errs.append(str(e)[:200]))
                pg.goto("http://127.0.0.1:%d/" % self.port, wait_until="domcontentloaded"); pg._ok = SO.boot(pg); return pg

            def all(self):
                o = {}
                for k, v in self.cl.rows.items():
                    if k == "main" or str(k).startswith("pt-"):
                        for n, x in ((v or {}).get("data") or {}).items():
                            o[n] = (o.get(n, []) + x) if isinstance(x, list) else (dict(o.get(n) or {}, **x) if isinstance(x, dict) else x)
                return o

            def quiet(self, pg, sec=60):
                """올리고 받는 것이 6초 동안 없을 때까지"""
                t = time.time()
                while time.time() - t < sec:
                    a = len(self.cl.log); ST.spin([pg], 6)
                    if len(self.cl.log) == a or all(x[2] == "check" for x in self.cl.log[a:]):
                        return True
                return False

            def wait(self, pg, v, sec=60):
                """적은 안내 말이 클라우드에 갈 때까지(모아 올리기 — 앞 올림과 20초 벌어짐), 그리고 조용해질 때까지"""
                t = time.time()
                while time.time() - t < sec and self.all().get("kioskNote") != v:
                    ST.spin([pg], 1)
                return self.quiet(pg)

            def end(self):
                try:
                    self.c.close()
                except Exception:
                    pass
                self.h.shutdown()

        used = lambda pg: sum(len(k) + n for k, n in pg.evaluate("() => window.__rawKeys()").items())
        fits = lambda pg: pg.evaluate("() => { const t = localStorage.getItem('his-sys-v4'); return JSON.stringify(window.__L.state.data).length > 1000 && window.__hisArcRawLen() === (window.__raw('his-sys-v4') || '').length && t.length; }")
        pick = lambda o: {"담당": o["classes"][0].get("owner"), "보강": o["classes"][0]["makeups"][0]["note"], "프로필": o["profileComments"]["s1"], "상담": o["counsels"][0]["note"], "현금": o["cash"][0]["amt"], "첫 잔액": o.get("cashOpening"), "퇴원": o["leftStudents"][0]["memo"], "일정": o["teacherCalendar"]["관리자"][0]["text"], "시험 이름": o["testNames"]["a"]}
        ids = lambda o: {x["id"] for x in o.get("records", [])}
        bans = lambda pg: pg.evaluate("() => window.__bans")

        def split(w):
            """클라우드를 줄로 나눠 두기(기기 하나가 한 번 연 것과 같음)"""
            pg = w.phone(); w.quiet(pg); w.c.close()

        def P1():
            D = seed(); w = W(D); t = w.cl.now(); pg = w.phone(); w.quiet(pg)
            ck("P1 켜짐 · 오류 0", pg._ok and not pg._errs, pg._errs); ck("P1 띠 없음", not bans(pg), bans(pg))
            ck("P1 이 기기에 들어감(전체 %dK자)" % (len(json.dumps(D, ensure_ascii=False, separators=(",", ":"))) // 1000), bool(fits(pg)) and used(pg) < CAP, "쓴 칸 %dK / 2,621K" % (used(pg) // 1000))
            ck("P1 화면 자료의 일지 수 = 클라우드", len(json.loads(pg.evaluate(FULL))["records"]) == len(D["records"]) == len(ids(w.all())), len(ids(w.all())))
            pg.close(); t = w.cl.now(); time.sleep(0.2); pg = w.open(); w.quiet(pg)
            ck("P1 다시 열면 받기 0 · 보내기는 접속 기록뿐", w.cl.count("pull", t) == 0 and not [x for x in w.cl.rows_pushed(t) if x not in ("main", "pt-log")], "받기 %s · 보낸 줄 %s" % (w.cl.count("pull", t), w.cl.rows_pushed(t)))
            ck("P1 다시 연 화면 자료 그대로 · 띠 없음", len(json.loads(pg.evaluate(FULL))["records"]) == len(D["records"]) and not bans(pg), bans(pg)); w.end()

        def P2():
            D = seed(); O = stale(D); extra = {"id": "rPhone", "classId": "C1", "studentId": "s1", "date": O["records"][0]["date"][:8] + "28", "lesson": "휴대폰에만 있던 일지", "attendance": "출석", "homework": "완료", "comment": "", "editT": 5}; O["records"].append(extra)
            w = W(D); split(w); a = pick(w.all()); n = ids(w.all()); t = w.cl.now()
            pg = w.phone({DK: json.dumps(O, ensure_ascii=False, separators=(",", ":")), RV: "2"}); ck("P2 옛 값 심음", pg.evaluate("() => !window.__seedErr"), pg.evaluate("() => window.__seedErr || ''")); w.quiet(pg); b = pick(w.all())
            ck("P2 여는 것만으로 클라우드의 새 값이 안 바뀜", a == b, {k: "%s → %s" % (a[k], b[k]) for k in a if a[k] != b[k]})
            ck("P2 휴대폰에만 있던 일지는 클라우드로 · 다른 일지 그대로", ids(w.all()) == n | {"rPhone"}, (len(n), len(ids(w.all())))); v = json.loads(pg.evaluate(FULL))
            ck("P2 화면 자료도 새 값", pick(v) == a and len(v["records"]) == len(n) + 1, pick(v)); ck("P2 띠 없음 · 이 기기에 들어감", not bans(pg) and bool(fits(pg)), bans(pg))
            pg.evaluate(NOTE, "휴대폰에서 적은 안내"); w.wait(pg, "휴대폰에서 적은 안내"); q = w.all(); ck("P2 휴대폰에서 무엇을 적어도 새 값 그대로", pick(q) == a and q.get("kioskNote") == "휴대폰에서 적은 안내", (q.get("kioskNote"), {k: "%s → %s" % (a[k], pick(q)[k]) for k in a if a[k] != pick(q)[k]}))
            pg.close(); t = w.cl.now(); time.sleep(0.2); pg = w.open(); w.quiet(pg); ck("P2 다시 열면 받기 0 · 새 값 그대로", w.cl.count("pull", t) == 0 and pick(w.all()) == a and not bans(pg), "받기 %s" % w.cl.count("pull", t)); w.end()

        def P3():
            D = seed(); w = W(D); split(w); pg = w.phone(); w.quiet(pg); rid = D["records"][-1]["id"]; old = D["records"][3]["id"]
            pg.evaluate(EDIT, [rid, "휴대폰에서 고친 말"]); ST.spin([pg], 1); pg.evaluate(EDIT, [old, "지난 달도 고침"]); s = []
            for _ in range(30):
                ST.spin([pg], 1); s.append(pg.evaluate(SYNC))
            g = lambda o, i: next((x["comment"] for x in o["records"] if x["id"] == i), None); q = w.all()
            ck("P3 클라우드에 두 일지", (g(q, rid), g(q, old)) == ("휴대폰에서 고친 말", "지난 달도 고침"), (g(q, rid), g(q, old))); ck("P3 이 기기에도 · 띠 없음", bool(fits(pg)) and g(json.loads(pg.evaluate(FULL)), old) == "지난 달도 고침" and not bans(pg), bans(pg))
            ck("P3 «저장됨»", s[-1].startswith("저장됨") and not any("실패" in x for x in s), sorted(set(x.split(" ·")[0] for x in s))); pg.close(); pg = w.open(); w.quiet(pg); q = json.loads(pg.evaluate(FULL)); ck("P3 다시 열어도 그대로", (g(q, rid), g(q, old)) == ("휴대폰에서 고친 말", "지난 달도 고침")); w.end()

        def P4():
            D = seed(); w = W(D); split(w); pg = w.phone(js=NOZIP_JS); w.quiet(pg); ck("P4 압축이 안 되는 기기 — 켜짐 · 띠 없음", pg._ok and not bans(pg), bans(pg)); pg.evaluate(NOTE, "안내 말 하나"); s = []
            for _ in range(28):
                ST.spin([pg], 1); s.append(pg.evaluate(SYNC).split(" ·")[0])
            ck("P4 «저장 중…» 뒤 «저장됨» · 실패 글 없음", s[-1] == "저장됨" and not any("실패" in x for x in s), sorted(set(s))); ck("P4 클라우드에 있음 · 띠 없음", w.all().get("kioskNote") == "안내 말 하나" and not bans(pg), (w.all().get("kioskNote"), bans(pg))); w.end()

        def P5():
            D = seed(); w = W(D); split(w); pg = w.phone(js=NOZIP_JS); w.quiet(pg); w.cl.fail = True; t0 = time.time(); pg.evaluate(NOTE, "끊긴 채 적음"); at = None
            while time.time() - t0 < 80 and at is None:
                ST.spin([pg], 1)
                if bans(pg):
                    at = time.time() - t0
            ck("P5 끊긴 채 8초 남짓 뒤에 빨간 띠 하나", at is not None and 6 <= at <= 25 and len(bans(pg)) == 1 and bans(pg)[0].startswith("fail"), "%s초 · %s" % (at and round(at), bans(pg))); ck("P5 상태 글 «저장 실패…»", "실패" in pg.evaluate(SYNC), pg.evaluate(SYNC))
            w.cl.fail = False; ok = ST.until(pg, "() => !document.getElementById('__his_store_banner')", 60); ST.spin([pg], 3)
            ck("P5 이어지면 저절로 올라가고 띠가 사라짐", ok and w.all().get("kioskNote") == "끊긴 채 적음" and pg.evaluate(SYNC).startswith("저장됨"), (w.all().get("kioskNote"), pg.evaluate(SYNC))); w.end()

        def P6():
            D = seed(1500000); w = W(D); split(w); pg = w.phone(); w.quiet(pg); w.cl.fail = True
            pg.evaluate("() => { window.__L.setState((s) => { const d = __hisCloneData(s.data); d.cashOpening = 777; d.testNames.a = '휴대폰에서 바꾼 이름'; window.__L.persist(d); return { data: d }; }); return 1; }"); ST.spin([pg], 4)
            pg.evaluate("() => { Object.defineProperty(document, 'visibilityState', { value: 'hidden', configurable: true }); document.dispatchEvent(new Event('visibilitychange')); }"); ST.spin([pg], 1); pg.close(); w.cl.fail = False
            pg = w.open(); w.quiet(pg); q = w.all(); ck("P6 못 올린 채 닫은 값이 다시 열 때 올라감", (q.get("cashOpening"), q["testNames"]["a"]) == (777, "휴대폰에서 바꾼 이름"), (q.get("cashOpening"), q["testNames"]["a"])); w.end()

        def P7():
            D = seed(); w = W(D); split(w); pg = w.phone(); w.quiet(pg); i = pg.evaluate("() => { const x = window.__L._storeInfo(); return [x.capTxt, x.cap, x.pct, x.used]; }"); ck("P7 저장 칸 2,560KB", i[0] == "2,560KB" and i[1] == CAP and i[3] == used(pg), i)
            k = pg.evaluate("() => { const L = window.__L; L._clipMigDone = 1; L._storeWarned = false; const f = L._storeInfo; L._storeInfo = () => Object.assign(f.call(L), { pct: 93 }); L._storeWatch(); L._storeInfo = f; const b = document.getElementById('__his_store_banner'); return b ? b.textContent : ''; }"); ck("P7 80% 노란 띠는 아이폰에 안 뜸", k == "", k); w.end()

        def P8():
            D = seed(); w = W(D); split(w); pg = w.phone(); w.quiet(pg); out = os.environ.get("HIS_SHOT")
            if out:
                pg.screenshot(path=out)
            ck("P8 휴대폰 첫 화면 — 띠 없음 · 오류 0", not bans(pg) and not pg._errs, (bans(pg), pg._errs)); w.end()

        for n, f in (("P1", P1), ("P2", P2), ("P3", P3), ("P4", P4), ("P5", P5), ("P6", P6), ("P7", P7), ("P8", P8)):
            if ONLY and n not in ONLY:
                continue
            t = time.time()
            try:
                f()
            except Exception as e:
                ck(n + " 도중 멈춤", False, repr(e)[:300])
            print("     %s %.0f초" % (n, time.time() - t), flush=True)
        br.close()
    bad = res.count(False); print("%s — %d개 중 %d개 통과" % ("OK" if not bad else "실패", len(res), len(res) - bad)); return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
