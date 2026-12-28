# -*- coding: utf-8 -*-
"""시험 기록 · 답안 «나중에 고친 값이 이김» 검사 (his-exstamp) — 가짜 학생 · 가짜 클라우드 · 진짜 관문 · 앱 코드.

    py _check/his-exstamp.py [--only A,B,…] [--index 다른_index.html] [--old 옛판_index.html]

왜(CLAUDE.md §8-290): 시험 기록에 «고친 시각»이 없어 합칠 때 늘 자기 기기 값이 이겼다 → 한 PC 에서 고친 등급 · 메모가
다른 PC 에서는 옛 값으로 남고, 그 PC 가 무엇을 저장하면 클라우드도 옛 값으로 돌아갔다. v33.431 에 돌리면 1 · 3 · 4 · 8 · 9 가 실패한다.

  A  1 칸 하나씩 고침(등급 · 메모 · 점수 · 유형 · 반) → 다른 PC 의 저장소 · 화면이 확인 두 번 안에 같음 · 올리기 멎음 / 2 두 PC 가 다른 칸을 같은 때 / 3 메모 지움이 안 돌아옴 / 고치기 창 · 치는 중에 온 값
  B  4 옛 갈림(시각 없음) — 빈칸 ↔ 채움은 채워지고 멎음 · 채움 ↔ 다른 채움은 자기 값을 안 잃음 · 주고받는 횟수 / 9 아무도 안 쓰는 옛 키 셋이 한 번 지워지고 멎음
  C  5 답안(레벨테스트 · 학원 · 학교) — 채점 · 고침 · 서술형 · 메모가 다른 PC 에 · 안 줄어듦 · 저절로 다시 셈이 손으로 고친 칸을 안 덮음
  D  6 옛 판(v33.431) PC 와 섞여도 새 판의 값이 남고 기록이 안 줄어듦
  E  7 지우기 · 되돌리기 · 반 이동 · 가져오기 · 시점 복원이 그대로(저절로 고친 것에 시각이 안 붙음)
  F  8 옛 사본을 든 기기가 켜져도(받기 → 합치기 → 저장) 시각 있는 값이 안 되돌아감
"""
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import time

from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
_sp = importlib.util.spec_from_file_location("his_storm", os.path.join(HERE, "his-storm.py"))
ST = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(ST)
ARG = lambda k: (sys.argv[sys.argv.index(k) + 1] if k in sys.argv else None)
if ARG("--index"):
    ST.INDEX = os.path.abspath(ARG("--index"))
ONLY = (ARG("--only") or "A,B,C,D,E,F").split(",")
BOOTED = "() => { var g=document.getElementById('cloud-gate'); return !!document.querySelector('.sc-host') && (!g || g.style.display==='none'); }"
res = []


def ck(name, ok, extra=""):
    res.append(bool(ok))
    print("  %s  %s%s" % ("OK " if ok else "실패", name, (" — " + str(extra)[:300]) if extra != "" else ""))


def seed():
    d = ST.seed()
    ex = lambda i, sid, **k: dict({"id": i, "classId": "C1", "studentId": sid, "category": "학원시험", "title": "가짜 시험 " + i, "date": "2026.12.0%d" % (1 + int(i[1:]) % 9),
                                   "score": "70", "total": "100", "grade": "4", "wrongTypes": ["빈칸"], "memo": "처음 메모"}, **k)
    d["exams"] = [ex("e%d" % i, "s%d" % (1 + i % 3)) for i in range(1, 9)]
    qs = [{"no": i, "key": 1, "pt": 10, "group": "", "type": ("빈칸" if i % 2 else "순서"), "sub": (1 if i == 10 else 0)} for i in range(1, 11)]
    d["examSets"] = [{"id": "x1", "name": "가짜 학교 시험", "date": "2026.12.05", "grade": "고2", "kind": "academy", "questions": qs, "submissions": {}, "createdT": 1, "keyT": 1}]
    d["deletedExams"] = []
    return d


def device(br, port, label, data, html=None, extra=None):
    ctx = br.new_context(viewport={"width": 1440, "height": 900}, service_workers="block")
    ls = {"__DEV": label, "his-user-v1": "관리자", "__cloud_at": ST.SEED_TS, "__his_remember": "1",
          "sb-test-auth-token": json.dumps({"user": {"email": "benjamin@his.kr", "user_metadata": {}}})}
    if data is not None:
        ls["his-sys-v4"] = json.dumps(data, ensure_ascii=False)
    ls.update(extra or {})
    ctx.add_init_script("(function(){try{if(localStorage.getItem('__seeded')==='1')return;var m=%s;for(var k in m){localStorage.setItem(k,m[k]);}localStorage.setItem('__seeded','1');}catch(e){}})();"
                        % json.dumps(ls, ensure_ascii=False))
    host = "127.0.0.1:%d" % port

    def route(r):
        u = r.request.url
        if html is not None and u.split("?")[0] == "http://%s/" % host:
            r.fulfill(status=200, body=html, content_type="text/html; charset=utf-8")
        elif host in u or u.startswith("data:") or u.startswith("blob:") or "unpkg.com/react" in u:
            r.continue_()
        else:
            r.fulfill(status=200, body="", content_type=("text/css" if (".css" in u or "css2" in u) else "text/javascript"))

    ctx.route("**/*", route)
    pg = ctx.new_page()
    pg._errs, pg._lab = [], label
    pg.on("pageerror", lambda e: pg._errs.append(str(e)[:200]))
    pg.on("dialog", lambda d: d.accept())
    pg.goto("http://%s/" % host, wait_until="domcontentloaded")
    if not (ST.until(pg, BOOTED, 70) and ST.until(pg, ST.FIBER, 15)):
        raise SystemExit("앱이 안 뜸 — 인터넷(React 받기) 확인 " + str(pg._errs[:2]))
    return pg


def cloud_new(data):
    c = ST.Cloud()
    c.rows["main"] = {"data": ST.jsonb_norm(data), "updated_at": ST.SEED_TS, "client_id": "seed"}
    h = ST.serve(c)
    return c, h.server_address[1]


def cdata(c, key):
    out = []
    for k, v in sorted(c.rows.items()):
        if k == "main" or k.startswith("pt-"):
            out += ((v.get("data") or {}).get(key) or [])
    return out


drain = lambda pg: pg.evaluate("async () => { await window.__hisSyncDrain(12000); return 1; }")


def pull(pg):
    pg.evaluate("async () => { try { document.activeElement && document.activeElement.blur(); } catch(e){} await window.__hisSilentRefresh(); return 1; }")
    pg.wait_for_timeout(300)


def sync(*pgs):          # 올리고 — 모두 확인 두 번
    for _ in (0, 1):
        for p in pgs:
            drain(p)
        for p in pgs:
            pull(p)


# 저장 길목(persist · _persistSoon)으로 한 칸 고치기 — 화면의 고침과 같은 꼴
def edit(pg, eid, patch, soon=False):
    pg.evaluate("""([id, p, soon]) => { const L = window.__L; L.setState((s) => { const dd = __hisCloneData(s.data); const x = dd.exams.find((e) => e.id === id); Object.assign(x, p);
      if (soon) L._persistSoon(dd); else L.persist(dd); return { data: dd }; }); return 1; }""", [eid, patch, soon])
    pg.wait_for_timeout(500 if soon else 60)


def rec(pg, eid):         # [저장소, 화면]
    return pg.evaluate("(id) => [((JSON.parse(localStorage.getItem('his-sys-v4')).exams) || []).find((e) => e.id === id) || null, ((window.__L.state.data.exams) || []).find((e) => e.id === id) || null]", eid)


def both(pg, eid, f, v):
    a, b = rec(pg, eid)
    n = lambda x: ("" if (x or {}).get(f) in (None, []) else x.get(f))
    return n(a) == v and n(b) == v


def show(pg, eid, f):
    a, b = rec(pg, eid)
    return "저장소 %s · 화면 %s" % ((a or {}).get(f), (b or {}).get(f))


def quiet(c, pgs, secs=36):   # 가만히 두었을 때의 올리기 수
    t = c.now()
    ST.spin(pgs, secs)
    return c.count("push", t)


def rounds(c, t):              # 주고받은 횟수 — v33.450(§8-318)부터 줄마다 따로 확인하며 올리므로, 같은 기기가 2초 안에 잇달아 올린 줄은 한 번으로 센다
    g = []
    for at, dev, _ids in c.pushes:
        if at >= t:
            if g and g[-1][1] == dev and at - g[-1][0] < 2:
                g[-1][0] = at
            else:
                g.append([at, dev])
    return len(g)


def settle(c, pgs):           # 켠 뒤의 쓰기(오늘 알림 명부 등)가 가라앉을 때까지
    for p in pgs:
        ST.until(p, "() => { const L=window.__L; return !!(L && ((L.state.data.alertBlock||{})[L.today()])); }", 55)
    sync(*pgs)
    sync(*pgs)


def part_a(br):
    print("[A] 칸 하나씩 · 같은 때 · 지움")
    d = seed()
    c, port = cloud_new(d)
    a, b = device(br, port, "PC1", d), device(br, port, "PC2", d)
    settle(c, [a, b])
    todo = [("e1", "grade", "2", False), ("e2", "memo", "고친 메모", True), ("e3", "score", "88", False), ("e4", "wrongTypes", ["순서", "삽입"], False), ("e5", "classId", "C2", False)]
    for eid, f, v, soon in todo:
        edit(a, eid, {f: v}, soon)
    sync(a, b)
    bad = [f for eid, f, v, s in todo if not (both(b, eid, f, v) and both(a, eid, f, v))]
    ck("1 PC1 의 등급 · 메모 · 점수 · 유형 · 반 → PC2 저장소 · 화면", not bad, bad or "")
    n = a.evaluate("() => { const e = window.__L.state.data.exams; return [e.find((x) => x.id === 'e1').ft, e.filter((x) => x.ft).length]; }")
    ck("1 시각은 고친 칸에만", list((n[0] or {}).keys()) == ["grade"] and n[1] == 5, n)
    # PC2 가 다른 것을 저장해도(옛 값을 들고 있던 때의 사고) 클라우드 · PC1 이 안 되돌아감
    edit(b, "e6", {"memo": "PC2 다른 시험"})
    sync(b, a)
    bad = [f for eid, f, v, s in todo if not (both(b, eid, f, v) and both(a, eid, f, v)) or [x.get(f) for x in cdata(c, "exams") if x["id"] == eid] != [v]]
    ck("1 PC2 가 저장한 뒤에도 그대로(클라우드 · PC1 · PC2)", not bad and both(a, "e6", "memo", "PC2 다른 시험"), bad or "")
    edit(a, "e7", {"memo": "PC1 메모"})
    edit(b, "e7", {"score": "93"})
    sync(a, b)
    ck("2 같은 때 PC1 메모 · PC2 점수 → 둘 다 두 PC 에", all(both(p, "e7", "memo", "PC1 메모") and both(p, "e7", "score", "93") for p in (a, b)), show(a, "e7", "score") + " / " + show(b, "e7", "memo"))
    edit(a, "e8", {"memo": ""})
    sync(a, b)
    edit(b, "e8", {"score": "71"})
    sync(b, a)
    ck("3 PC1 이 지운 메모가 안 돌아옴", all(both(p, "e8", "memo", "") and both(p, "e8", "score", "71") for p in (a, b)), show(a, "e8", "memo") + " / " + show(b, "e8", "memo"))
    # 고치기 창(진짜 저장 단추 길): 열어 둔 사이 다른 PC 가 등급을 고치고, 여기서는 메모만 고쳐 저장
    b.evaluate("() => { const L = window.__L; const e = L.state.data.exams.find((x) => x.id === 'e3'); L.setState({ view:'exams', activeClassId:'C1', examStudentId:e.studentId }); return 1; }")
    b.wait_for_timeout(400)
    opened = b.evaluate("""() => { const L = window.__L; const fs = []; const seen = new Set(); const w = (o, d) => { if (!o || d > 6 || seen.has(o)) return; if (typeof o === 'function') { if (/editExam\\(/.test(String(o))) fs.push(o); return; } if (typeof o !== 'object' || o.nodeType) return; seen.add(o); for (const k of Object.keys(o)) w(o[k], d + 1); };
      w(L.renderVals().examRows, 0); for (const f of fs) { try { f({ stopPropagation(){}, preventDefault(){} }); } catch(e){} if (L.state.editingExamId === 'e3') return 1; } return fs.length ? 'x' + fs.length : 0; }""")
    if opened != 1:
        b.wait_for_timeout(300)
        opened = b.evaluate("() => window.__L.state.editingExamId === 'e3' ? 1 : 0")
    edit(a, "e3", {"grade": "1"})
    drain(a)
    pull(b)
    b.evaluate("() => { const L = window.__L; L.setState((s) => ({ examDraft: Object.assign({}, s.examDraft, { memo: '창에서 고침' }) })); return 1; }")
    b.wait_for_timeout(200)
    b.evaluate("() => { window.__L.renderVals().addExam(); return 1; }")
    b.wait_for_timeout(300)
    sync(b, a)
    ck("고치기 창을 연 사이 다른 PC 가 고친 등급 + 여기서 고친 메모 → 둘 다", opened == 1 and all(both(p, "e3", "grade", "1") and both(p, "e3", "memo", "창에서 고침") for p in (a, b)), "창 %s · %s / %s" % (opened, show(b, "e3", "grade"), show(a, "e3", "memo")))
    # 칸에 글을 치는 동안(화면 반영을 미룸) 받은 값이 저장소에만 있을 때 저장 → 안 덮임
    b.evaluate("() => { const i = document.createElement('input'); i.id = '__t9'; document.body.appendChild(i); i.focus(); return 1; }")
    edit(a, "e2", {"score": "99"})
    drain(a)
    b.evaluate("async () => { await window.__hisSilentRefresh(); return 1; }")
    edit(b, "e6", {"grade": "3"})
    drain(b)
    v = [x.get("score") for x in cdata(c, "exams") if x["id"] == "e2"]
    ck("치는 중에 온 값이 그때의 저장으로 안 덮임(저장소 · 클라우드)", (rec(b, "e2")[0] or {}).get("score") == "99" and v == ["99"], (rec(b, "e2")[0].get("score"), v))
    b.evaluate("() => { document.getElementById('__t9').remove(); return 1; }")
    sync(a, b)
    n = quiet(c, [a, b])
    ck("그 뒤 가만히 — 올리기 0", n == 0, n)
    ck("기록 수 그대로 8 · JS 오류 없음", len(cdata(c, "exams")) == 8 and not (a._errs + b._errs), (a._errs + b._errs)[:2])


def part_b(br):
    print("[B] 옛 갈림 · 옛 키")
    d1, d2 = seed(), seed()
    g = lambda d, i: d["exams"][i]
    g(d1, 0)["memo"] = ""; g(d2, 0)["memo"] = "PC2 만 있는 메모"
    g(d1, 1)["grade"] = "1"; g(d2, 1)["grade"] = ""
    g(d1, 2)["wrongTypes"] = []; g(d2, 2)["wrongTypes"] = ["순서"]
    g(d1, 3)["grade"] = "2"; g(d2, 3)["grade"] = "5"
    # 뜻은 같은데 적힌 꼴만 다른 것(빈칸 ↔ 없음 ↔ [] · 70 ↔ "70") — 서로 자기 꼴을 되올리면 안 멎는다
    g(d1, 4)["memo"] = ""; g(d2, 4).pop("memo"); g(d1, 5)["wrongTypes"] = []; g(d2, 5)["wrongTypes"] = ""; g(d1, 6)["score"] = 70; g(d1, 7)["wrongTypes"] = ["빈칸", "순서"]; g(d2, 7)["wrongTypes"] = ["순서", "빈칸"]
    ans = {str(i): (1 if i < 8 else 2) for i in range(1, 11)}
    d1["examSets"][0]["submissions"] = {"s1": {"answers": ans, "score": 70, "pct": 70, "grade": 4, "wrongTypes": ["순서"]}, "s2": {"answers": {}}, "s3": {"answers": ans, "score": 70, "pct": 70, "grade": 4, "wrongTypes": []}}
    d2["examSets"][0]["submissions"] = {"s1": {"answers": ans, "score": 70, "pct": 70, "grade": "", "wrongTypes": ["순서"]}, "s2": {"answers": ans, "score": 70, "pct": 70, "grade": 4, "wrongTypes": []}, "s3": {"answers": dict(ans, **{"1": 3}), "score": 60, "pct": 60, "grade": 5, "wrongTypes": []}}
    for d in (d1,):
        d["kioskChime"] = "옛 소리"; d["kioskChimeT"] = 5; d["audioDiag"] = {"t": 1, "v": "옛 진단"}
    c, port = cloud_new(d1)
    a, b = device(br, port, "PC1", d1), device(br, port, "PC2", d2)
    t0 = c.now()
    ST.spin([a, b], 45)
    settle(c, [a, b])
    ok = [all(both(p, "e1", "memo", "PC2 만 있는 메모") for p in (a, b)), all(both(p, "e2", "grade", "1") for p in (a, b)), all(both(p, "e3", "wrongTypes", ["순서"]) for p in (a, b))]
    ck("4 빈칸 ↔ 채움 → 두 PC 모두 채움(메모 · 등급 · 유형)", all(ok), ok)
    ck("4 채움 ↔ 다른 채움 → 두 PC 모두 자기 값을 안 잃음", both(a, "e4", "grade", "2") and both(b, "e4", "grade", "5"), show(a, "e4", "grade") + " / " + show(b, "e4", "grade"))
    sub = lambda p, s: p.evaluate("(s) => (window.__L.state.data.examSets.find((x) => x.id === 'x1').submissions || {})[s]", s) or {}
    ck("4 답안(시각 없음): 빈 등급이 채워지고 · 답 없는 쪽이 채점된 쪽 것으로", str(sub(b, "s1").get("grade")) == "4" and sub(a, "s2").get("score") == 70, (sub(b, "s1").get("grade"), sub(a, "s2").get("score")))
    ck("4 답안: 답이 서로 다르면 두 PC 모두 자기 것", sub(a, "s3").get("score") == 70 and sub(b, "s3").get("score") == 60, (sub(a, "s3").get("score"), sub(b, "s3").get("score")))
    n0, t1 = rounds(c, t0), c.now()
    m = quiet(c, [a, b], 90)
    n = rounds(c, t1)
    base = int(ARG("--nmax") or 5)   # 12-23 잰 값: v33.431 도 이 판도 90초에 4번
    ck("4 가만히 90초 — 주고받는 올리기가 v33.431 보다 안 많음(상한 %d)" % base, n <= base, "켠 뒤 %d번 · 90초 %d번(줄 %d)" % (n0, n, m))
    # 갈린 칸을 한 번 고치면 그때부터 하나
    edit(b, "e4", {"grade": "3"})
    sync(b, a)
    ck("4 갈린 칸을 고치면 두 PC 가 같아짐", all(both(p, "e4", "grade", "3") for p in (a, b)), show(a, "e4", "grade"))
    a.evaluate("() => { const L = window.__L; L.setState((s) => { const dd = __hisCloneData(s.data); const m = dd.examSets.find((x) => x.id === 'x1').submissions.s3; m.t = Date.now(); L.persist(dd); return { data: dd }; }); return 1; }")
    sync(a, b)
    has9 = lambda: [k for k in ("kioskChime", "kioskChimeT", "audioDiag") if any(k in ((v.get("data") or {})) for r, v in c.rows.items() if r == "main" or r == "pt-etc")]
    ck("9 옛 키 셋이 클라우드에서 사라짐", not has9(), has9())
    # 오래 켜 둔 PC1 의 화면 값에 옛 키가 남아 있는 채 저장(받을 줄이 없으면 합치기를 안 거치고 올라간다)
    for k in ("1", "2"):
        a.evaluate("(k) => { const L = window.__L; L.setState((s) => { const dd = __hisCloneData(s.data); dd.kioskChime = '옛 소리'; dd.kioskChimeT = 5; dd.audioDiag = { t: 1, v: '옛 진단' }; dd.exams.find((x) => x.id === 'e8').memo = '저장 ' + k; L.persist(dd); return { data: dd }; }); return 1; }", k)
        drain(a)
        got = has9()
        ck("9 화면 값에 옛 키를 쥔 PC 가 저장해도 줄에 안 담김(%s번째)" % k, not got, got)
        sync(b, a)
    t = c.now()
    ST.spin([a, b], 40)
    pr = c.rows_pushed(t)
    ck("9 그 뒤 main · pt-etc 올리기 0 · 모두 멎음", not pr and not has9(), pr)
    ck("JS 오류 없음", not (a._errs + b._errs), (a._errs + b._errs)[:2])


def part_c(br):
    print("[C] 답안")
    d = seed()
    c, port = cloud_new(d)
    a, b = device(br, port, "PC1", d), device(br, port, "PC2", d)
    settle(c, [a, b])
    sub = lambda p, s, e="x1": p.evaluate("([s, e]) => ((window.__L.state.data.examSets.find((x) => x.id === e) || {}).submissions || {})[s]", [s, e]) or {}
    lt = lambda p: p.evaluate("""([n]) => { const L = window.__L; const K = L._ltOmrKeys()['중등'].key; const ans = {}; for (let i = 1; i <= 45; i++) ans[i] = (i <= n) ? K[i - 1] : ((K[i - 1] % 5) + 1); L._ltRecordSub('중등', ans, 's4'); return 1; }""", [30])
    lt(a)
    sync(a, b)
    x = sub(b, "s4", "lt2026M")
    ck("5 레벨테스트 자동 채점 → PC2 · 시각이 적힘", (x.get("t") or 0) > 0 and x.get("score") == sub(a, "s4", "lt2026M").get("score") and len(x.get("answers") or {}) == 45, (x.get("t"), x.get("score")))
    b.evaluate("""() => { const L = window.__L; const K = L._ltOmrKeys()['중등'].key; const ans = {}; for (let i = 1; i <= 45; i++) ans[i] = K[i - 1]; L._ltRecordSub('중등', ans, 's4'); return 1; }""")
    sync(b, a)
    ck("5 PC2 에서 다시 채점 → PC1 도 새 점수", sub(a, "s4", "lt2026M").get("score") == 100, sub(a, "s4", "lt2026M").get("score"))
    grade = lambda p, sid: p.evaluate("(sid) => { window.__L.setState({ activeExamSetId: 'x1', examGradeStudentId: sid, examStep: 'grade' }); return 1; }", sid)
    for p, sid, no, v in ((a, "s1", 1, 1), (a, "s1", 2, 1), (a, "s1", 3, 2)):
        grade(p, sid)
        p.evaluate("([n, v]) => { window.__L.setExamAnswer(n, v); return 1; }", [no, v])
    a.wait_for_timeout(600)
    sync(a, b)
    s1 = a.evaluate("() => { const e = window.__L.state.data.exams.find((x) => x.examSetId === 'x1' && x.studentId === 's1'); return e ? [e.id, e.score, e.grade] : null; }")
    ck("5 학교 시험 답 넣기 → PC2 답안 · 성적 기록", sub(b, "s1").get("answers") == {"1": 1, "2": 1, "3": 2} and s1 and both(b, s1[0], "score", s1[1]), (sub(b, "s1").get("answers"), s1))
    grade(b, "s1")
    b.evaluate("() => { window.__L.setExamAnswer(4, 1); return 1; }")
    b.wait_for_timeout(600)
    sync(b, a)
    r2 = rec(b, s1[0])[1]
    ck("5 PC2 가 한 문항 더 → PC1 의 답안 · 점수 · 유형", len(sub(a, "s1").get("answers") or {}) == 4 and both(a, s1[0], "score", r2["score"]) and both(a, s1[0], "wrongTypes", r2["wrongTypes"]), show(a, s1[0], "score"))
    a.evaluate("() => { window.__L.setExamSubj(10, 1, 's1'); return 1; }")
    a.wait_for_timeout(600)
    sync(a, b)
    ck("5 서술형 맞음 → PC2 답안 · 점수", (sub(b, "s1").get("subj") or {}).get("10") == 1 and both(b, s1[0], "score", rec(a, s1[0])[1]["score"]), (sub(b, "s1").get("subj"), show(b, s1[0], "score")))
    a.evaluate("() => { window.__L.setAcadNote('s1', '학생 메모'); return 1; }")
    a.wait_for_timeout(600)
    b.evaluate("() => { window.__L.setExamAnswer(5, 1); return 1; }")
    b.wait_for_timeout(600)
    sync(a, b)
    ck("5 같은 때 PC1 학생 메모 · PC2 답 → 둘 다", all(sub(p, "s1").get("note") == "학생 메모" and len(sub(p, "s1").get("answers") or {}) == 5 for p in (a, b)), (sub(a, "s1").get("note"), sub(b, "s1").get("note")))
    # 다시 연 뒤 첫 저장(저장소와 화면을 합쳐 쓰는 자리)이 서술형 표시 지우기여도 옛 표시가 안 되살아남
    b.reload(wait_until="domcontentloaded")
    ST.until(b, BOOTED, 70); ST.until(b, ST.FIBER, 15)
    b.wait_for_timeout(1500)
    b.evaluate("() => { const L = window.__L; L.setState((s) => { const dd = __hisCloneData(s.data); const m = dd.examSets.find((x) => x.id === 'x1').submissions.s1; delete m.subj['10']; m.t = Date.now(); L.persist(dd); return { data: dd }; }); return 1; }")
    b.wait_for_timeout(200)
    v = b.evaluate("() => [JSON.parse(localStorage.getItem('his-sys-v4')), window.__L.state.data].map((d) => { const m = d.examSets.find((x) => x.id === 'x1').submissions.s1; return [(m.subj || {})['10'] == null, Object.keys(m.answers).length, m.note]; })")
    ck("5 다시 연 뒤 첫 저장이 서술형 표시 지우기 → 안 되살아남(답 · 메모 그대로)", v == [[True, 5, "학생 메모"], [True, 5, "학생 메모"]], v)
    b.evaluate("() => { const L = window.__L; L.setState((s) => { const dd = __hisCloneData(s.data); const m = dd.examSets.find((x) => x.id === 'x1').submissions.s1; (m.subj || (m.subj = {}))['10'] = 1; m.t = Date.now(); L.persist(dd); return { data: dd }; }); return 1; }")
    sync(b, a)
    # 손으로 고친 등급 — 다른 PC 가 채점 창을 열어(저절로 다시 셈) 덮지 않음
    edit(a, s1[0], {"grade": "1"})
    sync(a, b)
    b.evaluate("() => { window.__L._xnGoto('x1'); return 1; }")
    b.wait_for_timeout(700)
    sync(b, a)
    ck("5 손으로 고친 등급을 채점 창 열기(다시 셈)가 안 덮음", all(both(p, s1[0], "grade", "1") for p in (a, b)), show(a, s1[0], "grade") + " / " + show(b, s1[0], "grade"))
    a.evaluate("() => { const L = window.__L; L.setState({ activeExamSetId: 'x1' }); L.setExamQ(1, 'key', 2); return 1; }")
    a.wait_for_timeout(600)
    sync(a, b)
    ck("5 정답키를 고치면 두 PC 의 답안 점수 · 기록 점수가 같음", sub(a, "s1").get("score") == sub(b, "s1").get("score") and rec(a, s1[0])[1]["score"] == rec(b, s1[0])[1]["score"], (sub(a, "s1").get("score"), sub(b, "s1").get("score"), rec(b, s1[0])[1]["score"]))
    n = quiet(c, [a, b])
    ck("그 뒤 가만히 — 올리기 0 · JS 오류 없음", n == 0 and not (a._errs + b._errs), (n, (a._errs + b._errs)[:2]))


def old_html():
    p = ARG("--old")
    if p:
        return open(p, encoding="utf-8").read()
    r = subprocess.run(["git", "-C", ST.REPO, "show", "49afa51cc0165dbcba7a5896d43bb61537dd9561:index.html"], capture_output=True)
    return r.stdout.decode("utf-8") if r.returncode == 0 and r.stdout else None


def part_d(br):
    print("[D] 옛 판과 섞임")
    h = old_html()
    if not h:
        ck("6 옛 판 파일을 못 찾음(--old 로 주기)", False)
        return
    d = seed()
    c, port = cloud_new(d)
    a, b, o = device(br, port, "PC1", d), device(br, port, "PC2", d), device(br, port, "OLD", d, html=h)
    settle(c, [a, b, o])
    ver = lambda p: p.evaluate("() => (document.documentElement.innerHTML.match(/v33\\.4[0-9]+/) || [''])[0]")
    edit(a, "e1", {"grade": "1", "memo": "새 판 메모"})
    sync(a, b, o)
    edit(o, "e2", {"score": "55"})       # 옛 판에서 고침(시각 없음)
    edit(o, "e1", {"score": "44"})
    sync(o, a, b)
    sync(a, b, o)
    ck("6 옛 판이 저장해도 새 판 두 PC 의 고친 값이 남음", all(both(p, "e1", "grade", "1") and both(p, "e1", "memo", "새 판 메모") for p in (a, b)), show(b, "e1", "grade"))
    ck("6 옛 판 PC 는 자기가 고친 값을 안 잃음", both(o, "e2", "score", "55") and both(o, "e1", "score", "44"), show(o, "e2", "score"))
    ck("6 기록이 안 줄어듦(셋 다 8)", all(p.evaluate("() => window.__L.state.data.exams.length") == 8 for p in (a, b, o)))
    n = quiet(c, [a, b, o], 60)
    ck("6 가만히 60초 — 주고받기가 물러섬(6번 이하)", n <= 6, "%d번" % n)
    ck("JS 오류 없음", not (a._errs + b._errs + o._errs), (a._errs + b._errs + o._errs)[:2])


def part_e(br):
    print("[E] 지우기 · 되돌리기 · 반 이동 · 가져오기 · 복원")
    d = seed()
    c, port = cloud_new(d)
    a, b = device(br, port, "PC1", d), device(br, port, "PC2", d)
    settle(c, [a, b])
    ck("7 켠 뒤 저절로 붙은 시각 0", all(p.evaluate("() => window.__L.state.data.exams.filter((x) => x.ft).length") == 0 for p in (a, b)))
    # 한꺼번에 넣기의 되돌리기(진짜 함수 _sxUndo)
    edit(a, "e1", {"score": "90", "grade": "1"})
    sync(a, b)
    a.evaluate("() => { window.__L._sxUndo([{ id:'e1', prev:{ score:'70', grade:'4' }, neo:{ score:'90', grade:'1' } }]); return 1; }")
    a.wait_for_timeout(200)
    sync(a, b)
    ck("7 되돌리기도 다른 PC 에 감", all(both(p, "e1", "score", "70") and both(p, "e1", "grade", "4") for p in (a, b)), show(b, "e1", "score"))
    a.evaluate("() => { window.__L.moveStudent('s2', 'C2'); return 1; }")
    a.wait_for_timeout(200)
    sync(a, b)
    ck("7 반 이동 → 기록의 반도 두 PC 에", all(both(p, "e1", "classId", "C2") and both(p, "e4", "classId", "C2") for p in (a, b)), show(b, "e1", "classId"))
    a.evaluate("""() => { const L = window.__L; L.setState((s) => { const dd = __hisCloneData(s.data); dd.deletedExams.push('e2'); dd.exams = dd.exams.filter((x) => x.id !== 'e2'); L.persist(dd); return { data: dd }; }); return 1; }""")
    a.wait_for_timeout(100)
    edit(b, "e2", {"memo": "지우는 사이 고침"})
    sync(a, b)
    ck("7 지운 기록은 다른 PC 가 고쳤어도 사라진 채(지금처럼)", all(rec(p, "e2") == [None, None] for p in (a, b)))
    # 가져오기 — 시각을 남기지 않음
    tmp = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8")
    keep = a.evaluate("() => localStorage.getItem('his-sys-v4')")
    imp = json.loads(keep)
    [x for x in imp["exams"] if x["id"] == "e3"][0]["memo"] = "가져온 메모"
    json.dump(imp, tmp, ensure_ascii=False)
    tmp.close()
    txt = open(tmp.name, encoding="utf-8").read()
    os.unlink(tmp.name)
    n0 = a.evaluate("() => JSON.stringify(window.__L.state.data.exams.map((x) => x.ft || 0))")
    a.evaluate("(t) => { const f = new File([t], 'a.json', { type: 'application/json' }); window.__L.renderVals().importData({ target: { files: [f], value: '' } }); return 1; }", txt)
    a.wait_for_timeout(400)
    # v33.443 부터는 묻고 나서 바꾸고, 바꾸면 화면이 새로 열림(§8-310)
    a.evaluate("() => { setTimeout(() => window.__L._askRun(), 50); return 1; }")
    a.wait_for_timeout(2500)
    try:
        ST.until(a, BOOTED, 60)
        ST.until(a, ST.FIBER, 15)
    except Exception as e:
        print("   ", str(e)[:120])
    ck("7 가져오기 — 값은 들어오고 시각은 안 붙음", both(a, "e3", "memo", "가져온 메모") and a.evaluate("() => JSON.stringify(window.__L.state.data.exams.map((x) => x.ft || 0))") == n0, show(a, "e3", "memo"))
    sync(a, b)
    n = len(cdata(c, "exams"))
    # 시점 복원 — 백업 뒤에 고친 값이 백업 값으로(시각이 있어도)
    snap = json.loads(a.evaluate("() => localStorage.getItem('his-sys-v4')"))
    c.rows["snap_2026.12.20"] = {"data": ST.jsonb_norm(snap), "updated_at": "2026-12-20T00:00:00.000Z", "client_id": "x"}
    edit(a, "e5", {"grade": "9"})
    sync(a, b)
    fn = a.evaluate("() => { for (const k of Object.keys(window)) { try { const o = window[k]; if (o && typeof o === 'object' && typeof o.restore === 'function' && typeof o.list === 'function' && /__his/.test(k)) return k; } catch(e){} } return ''; }")
    try:
        a.evaluate("(k) => { setTimeout(() => window[k].restore('snap_2026.12.20'), 50); return 1; }", fn)
        a.wait_for_timeout(2500)
        ST.until(a, BOOTED, 60)
        ST.until(a, ST.FIBER, 15)
    except Exception as e:
        print("   ", str(e)[:120])
    sync(a, b)
    ck("7 시점 복원 → 두 PC 모두 백업 값", all(both(p, "e5", "grade", "4") for p in (a, b)) and len(cdata(c, "exams")) == n, fn + " · " + show(b, "e5", "grade"))
    # ft 가 화면 글 · 성장일지에 안 나옴
    leak = a.evaluate("""() => { const L = window.__L; const t = JSON.stringify(L._jrBuildX(L.state.data, 'C1', 's3') || {}); L.setState({ view: 'exams', activeClassId: 'C1', examStudentId: 's3' }); return /"ft"/.test(t); }""")
    a.wait_for_timeout(400)
    ck("ft 가 성장일지 · 화면 글에 없음", not leak and '"ft"' not in a.evaluate("() => document.body.innerText"))
    q = quiet(c, [a, b])
    ck("그 뒤 가만히 — 올리기 0 · JS 오류 없음", q == 0 and not (a._errs + b._errs), (q, (a._errs + b._errs)[:2]))


def part_f(br):
    print("[F] 옛 사본")
    d = seed()
    c, port = cloud_new(d)
    a = device(br, port, "PC1", d)
    settle(c, [a])
    edit(a, "e1", {"grade": "1"})
    edit(a, "e2", {"memo": ""})
    edit(a, "e3", {"wrongTypes": ["삽입"]})
    sync(a)
    a.context.close()                       # 고친 PC 는 꺼짐
    b = device(br, port, "OLDCOPY", d)      # 고치기 전 사본(시각 없음)을 든 기기가 켜짐
    ST.spin([b], 3)
    edit(b, "e7", {"memo": "다른 일"})
    sync(b)
    sync(b)
    cl = {x["id"]: x for x in cdata(c, "exams")}
    ck("8 옛 사본 기기의 화면 · 저장소", both(b, "e1", "grade", "1") and both(b, "e2", "memo", "") and both(b, "e3", "wrongTypes", ["삽입"]), show(b, "e1", "grade"))
    ck("8 클라우드도 안 되돌아감", cl["e1"]["grade"] == "1" and cl["e2"].get("memo", "") == "" and cl["e3"]["wrongTypes"] == ["삽입"] and cl["e7"]["memo"] == "다른 일", (cl["e1"]["grade"], cl["e2"].get("memo")))
    ck("기록 8 · JS 오류 없음", len(cl) == 8 and not b._errs, b._errs[:2])


def main():
    print("=" * 62)
    print(" 시험 기록 · 답안 «나중에 고친 값이 이김» (가짜 클라우드) · 판:", os.path.basename(ST.INDEX))
    with sync_playwright() as p:
        br = p.chromium.launch()
        for k, f in (("A", part_a), ("B", part_b), ("C", part_c), ("D", part_d), ("E", part_e), ("F", part_f)):
            if k in ONLY:
                f(br)
                for cx in list(br.contexts):
                    cx.close()
        br.close()
    print("-" * 62)
    print("  %d항목 전부 통과" % len(res) if all(res) else "  %d항목 중 실패 %d건" % (len(res), res.count(False)))
    return 0 if all(res) else 1


if __name__ == "__main__":
    sys.exit(main())
