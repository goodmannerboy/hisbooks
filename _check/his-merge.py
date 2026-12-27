# -*- coding: utf-8 -*-
"""PC 두 대 · 진짜 앱(크롬) — 다른 PC 가 고친 «시각 없는 칸»이 이 PC 때문에 옛 값으로 돌아가는가 (his-merge)

    py _check/his-merge.py                      # 모두(M1~M4 · 3분 안팎)
    py _check/his-merge.py --only M1,M2         # 고른 것만(갈라서 함께 돌릴 것)
    py _check/his-merge.py --index <파일>       # 다른 판(v33.448 로 돌리면 M1 · M2 · M3 이 걸린다)

왜: §8-318. 시각이 없는 칸(담당 선생님 · 보강 메모 · 상담 글 · 현금 기록 · 첫 잔액 · 퇴원생 메모 · 일정 글 · 시험 이름)은 서로 다르면 «이 기기 것»이 이겼다
→ 꺼져 있던 PC 를 켜는 것만으로 옛 값이 되올라갔고, 켜 둔 두 PC 는 서로 자기 값을 되올렸다. 크롬 없는 시험(가상 시계 · 섞음 · 며칠 뒤)은 his-merge.js · his-merge-fuzz.js.
진짜 관문 · 진짜 앱 · 가짜 클라우드(his-storm). 자료는 모두 지어낸 것. 실제 클라우드에는 아무것도 보내지 않는다.

보는 것
  M1 닫혀 있던 PC 를 켬 — 클라우드 · 화면 모두 새 값 · 되올린 것 없음
  M2 둘 다 켜 둠 — 1분 안에 두 화면이 같아지고 그 뒤로 서로 되올리지 않음
  M3 다른 PC 가 고친 바로 뒤, 아직 못 받은 이 PC 가 다른 것을 저장 — 두 쪽 것이 다 남음
  M4 같은 브라우저의 두 탭 — 한 탭이 고치고 다른 탭이 바로 저장 — 두 쪽 것이 다 남음
"""
import copy, importlib.util, os, sys, time
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
_sp = importlib.util.spec_from_file_location("his_store", os.path.join(HERE, "his-store.py"))
SO = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(SO)          # (his-store 가 --index 를 읽어 ST.INDEX 를 바꾼다)
ST = SO.ST
ONLY = [x for x in (sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else "").split(",") if x]

NAMES = ["담당", "보강", "상담", "현금", "첫 잔액", "퇴원", "일정", "시험 이름"]
OLD = ["옛담당", "옛 보강", "옛 상담", 100, 1000, "옛 메모", "옛 일정", "옛 이름"]
NEW = ["새담당", "새 보강", "새 상담", 900, 9999, "새 메모", "새 일정", "새 이름"]
EDIT = """(v) => { window.__L.setState((s) => { const d = __hisCloneData(s.data); const c = d.classes[0]; c.owner = v[0]; c.makeups[0].note = v[1]; d.counsels[0].note = v[2]; d.cash[0].amt = v[3]; d.cashOpening = v[4];
  d.leftStudents[0].memo = v[5]; d.teacherCalendar['관리자'][0].text = v[6]; d.testNames.a = v[7]; window.__L.persist(d); return { data: d }; }); return 1; }"""
NOTE = "(t) => { window.__L.setKioskNote(t); return 1; }"
STATE = "() => window.__L.state.data"


def seed():
    d = ST.seed(); c = d["classes"][0]
    c["owner"] = OLD[0]; c["makeups"] = [{"id": "mk1", "date": "2026.10.01", "note": OLD[1]}]
    d["counsels"] = [{"id": "k1", "studentId": c["students"][0]["id"], "date": "2026.10.01", "note": OLD[2]}]
    d["cash"] = [{"id": "h1", "amt": OLD[3], "memo": "현금"}]; d["cashOpening"] = OLD[4]; d["leftStudents"] = [{"id": "L1", "name": "퇴원생1", "memo": OLD[5]}]
    d["teacherCalendar"] = {"관리자": [{"id": "e1", "text": OLD[6], "date": "2026.10.05"}]}; d["testNames"] = {"a": OLD[7]}
    return d


def pick(o):
    try:
        return [o["classes"][0].get("owner"), o["classes"][0]["makeups"][0]["note"], o["counsels"][0]["note"], o["cash"][0]["amt"], o.get("cashOpening"), o["leftStudents"][0]["memo"], o["teacherCalendar"]["관리자"][0]["text"], o["testNames"]["a"]]
    except Exception as e:
        return [repr(e)]


def main():
    res = []

    def ck(name, ok, extra=""):
        res.append(bool(ok)); print("  %s  %s%s" % ("OK " if ok else "실패", name, (" — " + str(extra)[:420]) if extra != "" else ""), flush=True)

    diff = lambda v: {NAMES[i]: x for i, x in enumerate(v) if i >= len(NEW) or x != NEW[i]}

    with sync_playwright() as p:
        br = p.chromium.launch()

        class W:
            def __init__(self):
                self.cl = ST.Cloud(); self.cl.rows["main"] = {"data": ST.jsonb_norm(copy.deepcopy(seed())), "updated_at": ST.SEED_TS, "client_id": "seed"}
                self.h = ST.serve(self.cl); self.h.handle_error = lambda *a: None; self.port = self.h.server_address[1]; self.cs = []

            def pc(self, label):
                c, pg = SO.device(br, self.port, label, None, {}); self.cs.append(c); return c, pg, SO.boot(pg)

            def go(self, c):
                pg = c.new_page(); pg.goto("http://127.0.0.1:%d/" % self.port, wait_until="domcontentloaded"); return pg, SO.boot(pg)

            def all(self):
                o = {}
                for k, v in self.cl.rows.items():
                    if k == "main" or str(k).startswith("pt-"):
                        for n, x in ((v or {}).get("data") or {}).items():
                            o[n] = (o.get(n, []) + x) if isinstance(x, list) else (dict(o.get(n) or {}, **x) if isinstance(x, dict) else x)
                return o

            def until(self, pages, f, sec):
                t = time.time()
                while time.time() - t < sec:
                    if f():
                        return True
                    ST.spin(pages, 1)
                return False

            def end(self):
                for c in self.cs:
                    try:
                        c.close()
                    except Exception:
                        pass
                self.h.shutdown()

        def M1():
            w = W(); ca, a, o1 = w.pc("A"); cb, b, o2 = w.pc("B"); ST.spin([a, b], 10); a.close(); b.evaluate(EDIT, NEW)
            ok = w.until([b], lambda: pick(w.all()) == NEW, 40); b.close(); ck("M1 준비 — 다른 PC 의 고침이 클라우드에", o1 and o2 and ok, diff(pick(w.all()))); t = w.cl.now()
            a, o3 = w.go(ca); ST.spin([a], 14); ck("M1 켠 뒤 클라우드 — 새 값 그대로", o3 and pick(w.all()) == NEW, diff(pick(w.all()))); ck("M1 켠 PC 의 화면 — 새 값", pick(a.evaluate(STATE)) == NEW, diff(pick(a.evaluate(STATE))))
            ck("M1 켜면서 그 줄을 되올리지 않음", not [x for x in w.cl.rows_pushed(t) if x not in ("main", "pt-log")], w.cl.rows_pushed(t)); w.end()

        def M2():
            w = W(); ca, a, _ = w.pc("A"); cb, b, _ = w.pc("B"); ST.spin([a, b], 10); b.evaluate(EDIT, NEW)
            ok = w.until([a, b], lambda: pick(w.all()) == NEW and pick(a.evaluate(STATE)) == NEW, 60); ck("M2 켜 둔 다른 PC 의 화면도 새 값", ok, diff(pick(a.evaluate(STATE)))); ST.spin([a, b], 24); t = w.cl.now(); ST.spin([a, b], 26)
            ck("M2 그 뒤로 서로 되올리지 않음 · 새 값 그대로", w.cl.count("push", t) == 0 and pick(w.all()) == NEW and pick(b.evaluate(STATE)) == NEW, "보내기 %d · %s" % (w.cl.count("push", t), diff(pick(w.all())))); w.end()

        def both(name, w, a, b):
            """b 가 고친 1초 뒤(a 는 아직 못 받음) a 가 다른 것을 저장"""
            b.evaluate(EDIT, NEW); ST.spin([a, b], 1); a.evaluate(NOTE, "이 PC 가 적은 안내")
            f = lambda: pick(w.all()) == NEW and w.all().get("kioskNote") == "이 PC 가 적은 안내" and all(pick(x.evaluate(STATE)) == NEW and x.evaluate(STATE).get("kioskNote") == "이 PC 가 적은 안내" for x in (a, b))
            ok = w.until([a, b], f, 70); ST.spin([a, b], 14); ck(name, ok and f(), [diff(pick(w.all())), diff(pick(a.evaluate(STATE))), diff(pick(b.evaluate(STATE))), w.all().get("kioskNote")]); w.end()

        def M3():
            w = W(); ca, a, _ = w.pc("A"); cb, b, _ = w.pc("B"); ST.spin([a, b], 10); both("M3 아직 못 받은 PC 가 다른 것을 저장해도 두 쪽 것이 다 남음", w, a, b)

        def M4():
            w = W(); ca, a, _ = w.pc("A"); b, _ = w.go(ca); ST.spin([a, b], 10); both("M4 같은 브라우저의 두 탭 — 두 쪽 것이 다 남음", w, a, b)

        for n, f in (("M1", M1), ("M2", M2), ("M3", M3), ("M4", M4)):
            if ONLY and n not in ONLY:
                continue
            try:
                f()
            except Exception as e:
                ck(n + " 도중 멈춤", False, repr(e)[:300])
        br.close()
    print("  %d항목 중 실패 %d건 — CLAUDE.md §8-318" % (len(res), res.count(False)))
    return 1 if res.count(False) else 0


if __name__ == "__main__":
    sys.exit(main())
