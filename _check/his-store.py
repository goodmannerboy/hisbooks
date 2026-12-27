# -*- coding: utf-8 -*-
"""이 기기 저장 공간 검사 (his-store) — 일지 임시본이 쌓이지 않는지 · 가득 찼을 때 자리를 내고 클라우드에는 올라가는지.

    py _check/his-store.py                 # 지금 판(index.html)
    py _check/his-store.py --index <파일>  # 다른 판(고치기 전 판 비교용)

왜: 2026-12-14 원장님 PC 에서 «이 기기 저장 공간 80%» 경고. 실측 4,071K자 중 일지 임시본(hizsys_draft_<반>_<날짜>)이
659개 947K — 열어 보기만 해도 생기고 저장한 뒤에도 다시 쓰였으며 지우는 곳이 없었다. 가득 차면 본 데이터 저장이 실패하고
클라우드 올리기도 저장 가로채기 뒤에 있어 같이 멈췄다(죽은 __hisCloudPush). 기록: CLAUDE.md §8-278 · 옛 꼴 임시본 §8-279.

진짜 로그인 관문·동기화 코드를 그대로 돌리고 클라우드만 가짜(his-storm 의 로컬 서버). «가득 참»은 저장 함수 앞에
글자 수 상한(sessionStorage '__cap') · «본 데이터만 못 씀»('__capdk')을 걸어 흉내 낸다. 실제 클라우드에는 아무것도 보내지 않는다.

보는 것
  1 켠 뒤 한 번 정리: 14일 지난 임시본 중 «되살릴 입력 없음(저장이 다 담은 v2 · 빈 v2 · 빈 옛 꼴 · 깨진 글)»만 지움,
    넣은 값 있는 저장 안 된 것 · 한 학생만 개별 입력으로 저장된 날의 다른 학생 입력 · 옛 꼴 시험 끈 것 · 다른 반 · 14일 안은 남김
    · 옛 꼴(_v 없음)은 저장값 · 기본값(loadDraft)과 칸마다 견줘 열 때 바뀌는 것이 없으면 지움(앞 화면에서 따라온 남의 날짜 줄은 안 봄),
      저장값과 다른 입력 · 저장 기록 없는 학생의 입력은 남김(§8-279)
    · 정리한 뒤 70% 밑이면 이미 뜬 «N% 찼습니다» 띠를 내림
  2 열어 보기만 하면 임시본이 안 생김 · 3 고치면 생김 · 4 다른 반 갔다 오면 이어 쓰기 · 다시 열어도 이어 쓰기
  5 저장하면 사라지고 다시 안 생김
  6 가득 참 — 지울 수 있는 옛 임시본을 지워 자리를 내고 이 기기에 저장(남길 임시본은 그대로)
  7 더 지울 것이 없이 가득 참 — 이 기기엔 못 써도 클라우드에는 올라감 · 이 기기의 읽기는 최신 값 · «본 줄» 기록 지움
  8 가득 찬 채 다른 기기가 고친 것을 받아도 되덮지 않음 · 9 가만히 두면 보내기 0
 10 가득 찬 채 다시 열어도 클라우드의 최신 값으로 뜨고 되덮지 않음 · 11 자리가 나면 다시 이 기기에 씀
    (§8-318 부터 가득 찬 기기는 지난 달을 바로 압축해 넣는다 → 6~11 은 «압축을 못 하는 기기»(옛 사파리 · ?hisarc=0)로 본다: '__his_arc_off'.
     빨간 띠 없이 «저장됨»인지도 7 에서 본다. 압축으로 자리를 내는 길은 his-arc.py B2, 아이폰 엔진은 his-phone.py)
 12 옛 판이 «본 줄» 기록만 남기고 본 데이터는 못 쓴 기기(사파리) — 다른 기기가 다 꺼진 채 새 판으로 열어도 클라우드를 안 비움
"""
import importlib.util

import json
import os
import sys
import time

from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
_sp = importlib.util.spec_from_file_location("his_storm", os.path.join(HERE, "his-storm.py"))
ST = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(ST)          # (가짜 클라우드 · 서버 · 기다리기를 함께 쓴다 — 표준 출력 utf-8 도 여기서 걸린다)
if "--index" in sys.argv:
    ST.INDEX = os.path.abspath(sys.argv[sys.argv.index("--index") + 1])

# 저장 상한 흉내 — 앱보다 먼저 건다(앱의 저장 가로채기가 이것을 «원래 저장»으로 감싼다)
CAP_JS = r"""(function(){ try { var P = Storage.prototype, og = P.getItem, os = P.setItem;
  window.__ogGet = function(k){ return og.call(window.localStorage, k); };
  window.__lsUsed = function(){ var n = 0, L = window.localStorage; for (var i = 0; i < L.length; i++){ var k = L.key(i); n += k.length + (og.call(L, k) || '').length; } return n; };
  P.setItem = function(k, v){ if (this === window.localStorage){ var cap = og.call(window.sessionStorage, '__cap');
      if (k === 'his-sys-v4' && og.call(window.sessionStorage, '__capdk') === '1'){ window.__capHits = (window.__capHits || 0) + 1; throw new DOMException('test quota', 'QuotaExceededError'); }
      if (cap){ cap = +cap; var L = window.localStorage, n = 0; for (var i = 0; i < L.length; i++){ var kk = L.key(i); if (kk === k) continue; n += kk.length + (og.call(L, kk) || '').length; }
        n += String(k).length + String(v).length; if (n > cap){ window.__capHits = (window.__capHits || 0) + 1; throw new DOMException('test quota', 'QuotaExceededError'); } } }
    return os.call(this, k, v); };
} catch (e) {} })();"""


def ymd(days_ago):
    return time.strftime("%Y.%m.%d", time.localtime(time.time() - days_ago * 86400))


def seed(old):
    d = ST.seed()
    d["records"].append({"id": "rOld", "classId": "C1", "studentId": "s1", "date": old["a"], "lesson": "옛 수업",
                         "attendance": "출석", "homework": "완료", "editT": 1758000000000})
    d["records"].append({"id": "rOne", "classId": "C1", "studentId": "s1", "date": old["g"], "lesson": "개별 입력",
                         "attendance": "출석", "homework": "완료", "editT": 1758000000001})
    # 옛 꼴(§8-279) 견줄 저장된 일지 — o1 · o3 · o4 는 s1 만, o2 는 s1 · s2(수업 내용 · 회차 있음), o5 는 없음
    for i, (k, sids) in enumerate((("o1", ["s1"]), ("o2", ["s1", "s2"]), ("o3", ["s1"]), ("o4", ["s1"]))):
        for sid in sids:
            d["records"].append({"id": "rO%d%s" % (i, sid), "classId": "C1", "studentId": sid, "date": old[k], "lesson": "%s 수업" % k,
                                 "nextPrep": "", "session": "7", "attendance": "출석", "homework": "완료", "comment": "%s 저장된 말" % k,
                                 "gS": "90", "editT": 1758000000100 + i})
    return d


def drafts(old):
    T = 1765000000000
    a, b, c, dd, e, r = old["a"], old["b"], old["c"], old["d"], old["e"], old["r"]

    def v2(cid, date, ft, rows=None, lesson="", sv=None):
        return json.dumps({"date": date, "rows": rows or {}, "lesson": lesson, "nextPrep": "", "session": "3",
                           "skip": {"g": False, "st": False, "r": False, "h": False}, "_t": T, "_v": 2, "_ft": ft, "_cut": 0, "_sv": sv},
                          ensure_ascii=False)
    return {
        # 지울 것
        "hizsys_draft_C1_" + a: v2("C1", a, {"s1|" + a: {"comment": T}}, {"s1|" + a: {"comment": "저장된 날"}},
                                    sv={"s1|" + a: {"comment": T}}),                                                # 저장이 담은 칸뿐(되살릴 칸 없음)
        "hizsys_draft_C1_" + b: v2("C1", b, {"_c": {}, "_k": {}, "s2|" + b: {"comment": 0}}, {"s2|" + b: {"comment": ""}}),  # 넣은 값 없음(기본값만)
        "hizsys_draft_C1_" + e: json.dumps({"date": e, "rows": {}, "lesson": "", "nextPrep": "", "session": "2", "skip": {}}),  # 옛 꼴 · 빈 것
        "hizsys_draft_C1_" + old["f"]: "{깨진",                                                                       # 깨진 글
        "hizsys_draft_C1_" + old["i"]: v2("C1", old["i"], {"_c": {}, "_k": {}}, {"pad|" + old["i"]: {"comment": "x" * 4250000}}),  # 큰 빈 것(켤 때 80% 넘김)
        # 남길 것
        "hizsys_draft_C1_" + c: v2("C1", c, {"s2|" + c: {"comment": T}}, {"s2|" + c: {"comment": "남길 입력"}}),       # 넣은 값 · 저장 안 됨
        "hizsys_draft_C1_" + r: v2("C1", r, {"_c": {}, "_k": {}}),                                                     # 14일 안
        "hizsys_draft_C1_" + dd: json.dumps({"date": dd, "rows": {"s1|" + dd: {"comment": "옛 꼴 입력"}}, "lesson": "", "skip": {}}, ensure_ascii=False),  # 옛 꼴 · 넣은 값
        "hizsys_draft_C2_" + a: v2("C2", a, {"s4|" + a: {"comment": T}}, {"s4|" + a: {"comment": "다른 반"}}),        # 같은 날 저장은 C1 만
        "hizsys_draft_C1_" + old["g"]: v2("C1", old["g"], {"s2|" + old["g"]: {"comment": T}}, {"s2|" + old["g"]: {"comment": "개별 입력 날 다른 학생"}}),  # 그날 s1 만 개별 입력으로 저장됨
        "hizsys_draft_C1_" + old["h"]: json.dumps({"date": old["h"], "rows": {}, "lesson": "", "nextPrep": "", "session": "4", "skip": {"s1": {"g": True}}}),  # 옛 꼴 · 시험 끈 것만
    }


GONE = ["a", "b", "e", "f", "i"]
KEEP = ["c", "r", "d", "g", "h"]


def device(br, port, label, data, extra):
    ctx = br.new_context(viewport={"width": 1440, "height": 900}, service_workers="block")
    ls = {"__DEV": label, "his-user-v1": "관리자", "__cloud_at": ST.SEED_TS, "__his_remember": "1",
          "sb-test-auth-token": json.dumps({"user": {"email": "benjamin@his.kr", "user_metadata": {}}})}
    if data is not None:
        ls["his-sys-v4"] = json.dumps(data, ensure_ascii=False)
    ls.update(extra or {})
    ctx.add_init_script(CAP_JS)
    ctx.add_init_script("(function(){try{if(localStorage.getItem('__seeded')==='1')return;var m=%s;for(var k in m){localStorage.setItem(k,m[k]);}localStorage.setItem('__seeded','1');}catch(e){}})();"
                        % json.dumps(ls, ensure_ascii=False))
    host = "127.0.0.1:%d" % port

    def route(r):
        u = r.request.url
        if host in u or u.startswith("data:") or u.startswith("blob:") or "unpkg.com/react" in u:
            r.continue_()
        else:
            r.fulfill(status=200, body="", content_type=("text/css" if (".css" in u or "css2" in u) else "text/javascript"))

    ctx.route("**/*", route)
    pg = ctx.new_page()
    pg._errs = []
    pg.on("pageerror", lambda e: pg._errs.append(str(e)[:200]))
    pg.goto("http://%s/" % host, wait_until="domcontentloaded")
    return ctx, pg


BOOTED = "() => { var g=document.getElementById('cloud-gate'); return !!document.querySelector('.sc-host') && (!g || g.style.display==='none'); }"


def boot(pg):
    if not ST.until(pg, BOOTED, 70):
        return False
    return ST.until(pg, ST.FIBER, 15)


def main():
    old = {"a": ymd(30), "b": ymd(31), "c": ymd(32), "d": ymd(33), "e": ymd(34), "f": ymd(35), "g": ymd(36), "h": ymd(37), "i": ymd(38), "r": ymd(5),
           "o1": ymd(41), "o2": ymd(42), "o3": ymd(43), "o4": ymd(44), "o5": ymd(45)}
    today = ymd(0)
    cloud = ST.Cloud()
    data = seed(old)
    cloud.rows["main"] = {"data": ST.jsonb_norm(data), "updated_at": ST.SEED_TS, "client_id": "seed"}
    httpd = ST.serve(cloud)
    port = httpd.server_address[1]
    res = []

    def ck(name, ok, extra=""):
        res.append(bool(ok))
        print("  %s  %s%s" % ("OK " if ok else "실패", name, (" — " + str(extra)) if extra != "" else ""))

    def cloud_data():
        rows = {k: (v or {}).get("data") or {} for k, v in cloud.rows.items() if k == "main" or str(k).startswith("pt-")}
        out = {}
        for k in sorted(rows):
            out.update(rows[k])
        return rows, out

    def cloud_note():
        return ((cloud.rows.get("main") or {}).get("data") or {}).get("kioskNote")

    def cloud_tn():
        for k, v in cloud.rows.items():
            tn = ((v or {}).get("data") or {}).get("testNames")
            if isinstance(tn, dict) and tn.get("store9"):
                return tn.get("store9")
        return None

    print("=" * 62)
    print(" 이 기기 저장 공간 검사 — 임시본 정리 · 가득 찼을 때 (가짜 클라우드)")
    print(" 판:", ST.INDEX)
    print("=" * 62)
    with sync_playwright() as p:
        br = p.chromium.launch()
        ca, a = device(br, port, "PC", data, dict(drafts(old), __his_arc_off="1"))
        if not boot(a):
            print("  앱이 뜨지 않았습니다 — 인터넷(React 받기)을 확인하세요.", a._errs[:2])
            br.close()
            return 2
        # 1 켠 뒤 한 번 정리(앱은 켠 뒤 약 25초에 정리한다)
        # 옛 꼴(_v 없음 · v33.380 이전) 임시본 — 앱의 loadDraft(저장값 · 기본값)로 만들어 켠 뒤 정리(25초) 전에 넣는다
        a.evaluate("""(o) => { const L = window.__L, d = L.state.data; const ld = (sid, dt, x) => Object.assign({}, L.loadDraft(d, 'C1', sid, dt), x || {});
          const put = (dt, obj) => localStorage.setItem('hizsys_draft_C1_' + dt, JSON.stringify(Object.assign({ date: dt, rows: {}, lesson: '', nextPrep: '', session: '', skip: L._bdBaseSkip(d, 'C1', dt), _t: 1760000000000 }, obj)));
          put(o.o1, { rows: { ['s4|' + o.o2]: { attendance: '출석', comment: '앞 화면에서 따라온 줄' } }, session: String(L._sessionForDate(d, 'C1', o.o1)), skip: { g: false, st: false, r: false, h: false } });
          put(o.o2, { rows: { ['s1|' + o.o2]: ld('s1', o.o2, { attAuto: 0, attOk: 1 }), ['s2|' + o.o2]: ld('s2', o.o2) }, lesson: 'o2 수업', session: '7' });
          put(o.o3, { rows: { ['s1|' + o.o3]: ld('s1', o.o3, { comment: '저장 안 한 다른 말' }) } });
          put(o.o4, { rows: { ['s2|' + o.o4]: ld('s2', o.o4, { gS: '88' }) } });
          put(o.o5, { rows: { ['s3|' + o.o5]: ld('s3', o.o5) } });
          return 1; }""", old)
        ban0 = ST.until(a, "() => { var b = document.getElementById('__his_store_banner'); return !!b && b.getAttribute('data-kind') === 'warn'; }", 15)
        keys = lambda: a.evaluate("() => { var o=[]; for (var i=0;i<localStorage.length;i++){ var k=localStorage.key(i); if (k.indexOf('hizsys_draft_')===0) o.push(k); } return o.sort(); }")
        ST.until(a, "() => !localStorage.getItem('hizsys_draft_C1_%s')" % old["b"], 45)
        a.wait_for_timeout(1500)
        ks = keys()
        gone = [x for x in GONE if ("hizsys_draft_C1_" + old[x]) in ks]
        keep = [x for x in KEEP if ("hizsys_draft_C1_" + old[x]) not in ks] + ([] if ("hizsys_draft_C2_" + old["a"]) in ks else ["C2"])
        ck("켠 뒤 정리 — 저장된 날 · 넣은 값 없음 · 빈 옛 꼴 · 깨진 글 지움", not gone, ("남음 %s" % gone) if gone else "")
        ck("켠 뒤 정리 — 넣은 값 있는 저장 안 된 것 · 옛 꼴 입력 · 다른 반 · 14일 안은 남김", not keep, ("지워짐 %s" % keep) if keep else "")
        ck("켠 뒤 정리 — 한 학생만 개별 입력으로 저장된 날의 다른 학생 입력 · 옛 꼴 시험 끈 것은 남김",
           ("hizsys_draft_C1_" + old["g"]) in ks and ("hizsys_draft_C1_" + old["h"]) in ks)
        og = [x for x in ("o1", "o2", "o5") if ("hizsys_draft_C1_" + old[x]) in ks]
        ok_ = [x for x in ("o3", "o4") if ("hizsys_draft_C1_" + old[x]) not in ks]
        ck("옛 꼴 — 열어 보기만(앞 화면에서 따라온 남의 날짜 줄) · 저장값과 같음 · 기록 없는 학생 기본값만은 지움", not og, ("남음 %s" % og) if og else "")
        ck("옛 꼴 — 저장값과 다른 입력 · 저장 기록 없는 학생의 입력은 남김", not ok_, ("지워짐 %s" % ok_) if ok_ else "")
        ck("정리한 뒤 70% 밑이면 이미 뜬 «N% 찼습니다» 띠를 내림", ban0 and a.evaluate("() => !document.getElementById('__his_store_banner')"),
           "켤 때 띠 %s · 정리 뒤 띠 %s" % (ban0, a.evaluate("() => { var b = document.getElementById('__his_store_banner'); return b ? b.getAttribute('data-kind') : '없음'; }")))

        # 2~5 임시본 쓰기
        tk = "hizsys_draft_C1_" + today
        a.evaluate("() => { window.__L.openBulkFor('C1'); return 1; }")
        a.wait_for_timeout(3000)
        ck("열어 보기만 하면 임시본이 안 생김", a.evaluate("(k) => localStorage.getItem(k) === null", tk))
        a.evaluate("() => { window.__L.setBulk('s1', 'comment', '이어 쓰기 검사'); return 1; }")
        a.wait_for_timeout(2500)
        got = a.evaluate("(k) => { var v = localStorage.getItem(k); if (!v) return ''; var o = JSON.parse(v); return ((o.rows || {})['s1|' + o.date] || {}).comment || ''; }", tk)
        ck("고치면 임시본이 생김", got == "이어 쓰기 검사", got)
        a.evaluate("() => { window.__L.openBulkFor('C2'); return 1; }")
        a.wait_for_timeout(1500)
        a.evaluate("() => { window.__L.openBulkFor('C1'); return 1; }")
        a.wait_for_timeout(1500)
        cont = a.evaluate("(t) => (((window.__L.state.bulk.rows || {})['s1|' + t]) || {}).comment || ''", today)
        ck("다른 반 갔다 오면 이어 쓰기", cont == "이어 쓰기 검사", cont)
        a.reload(wait_until="domcontentloaded")
        boot(a)
        t_re = time.time()
        a.wait_for_timeout(2000)
        a.evaluate("() => { window.__L.openBulkFor('C1'); return 1; }")
        a.wait_for_timeout(2000)
        cont2 = a.evaluate("(t) => (((window.__L.state.bulk.rows || {})['s1|' + t]) || {}).comment || ''", today)
        ck("다시 열어도 이어 쓰기", cont2 == "이어 쓰기 검사", cont2)
        a.evaluate("() => { window.__L.saveBulk(false); return 1; }")
        a.wait_for_timeout(3500)
        saved = a.evaluate("(t) => (window.__L.state.data.records || []).some((r) => r.classId === 'C1' && r.studentId === 's1' && r.date === t && r.comment === '이어 쓰기 검사')", today)
        ck("저장하면 일지에 들어가고 임시본은 사라진 채 다시 안 생김", saved and a.evaluate("(k) => localStorage.getItem(k) === null", tk),
           "일지 %s · 임시본 %s" % (saved, a.evaluate("(k) => localStorage.getItem(k) !== null", tk)))
        a.evaluate("() => { window.__L.setState({ view: 'home' }); return 1; }")
        a.wait_for_timeout(800)

        # 6 가득 참 — 지울 수 있는 옛 임시본으로 자리 내기(켠 뒤 한 번 정리가 지나간 뒤에 넣는다)
        rest = 32 - (time.time() - t_re)
        if rest > 0:
            ST.spin([a], rest)
        bigk = "hizsys_draft_C1_" + ymd(40)
        a.evaluate("(k) => { localStorage.setItem(k, JSON.stringify({ date: k.slice(-10), rows: { pad: { comment: 'x'.repeat(60000) } }, lesson: '', _v: 2, _ft: { _c: {}, _k: {} } })); return 1; }", bigk)
        a.evaluate("() => { sessionStorage.setItem('__cap', String(window.__lsUsed() + 2000)); return 1; }")
        a.evaluate("() => { window.__L.setKioskNote('가득 1 ' + 'y'.repeat(9000)); return 1; }")
        a.wait_for_timeout(3500)
        real1 = a.evaluate("() => { try { return (JSON.parse(window.__ogGet('his-sys-v4')).kioskNote || '').slice(0, 4); } catch (e) { return 'x'; } }")
        ck("가득 참 → 옛 빈 임시본을 지워 자리를 내고 이 기기에 저장", real1 == "가득 1" and a.evaluate("(k) => localStorage.getItem(k) === null", bigk),
           "저장 %r · 큰 임시본 %s" % (real1, a.evaluate("(k) => localStorage.getItem(k) === null ? '지움' : '남음'", bigk)))
        ck("자리 낼 때도 남길 임시본은 그대로", a.evaluate("(k) => localStorage.getItem(k) !== null", "hizsys_draft_C1_" + old["c"]))

        # 7 더 지울 것 없이 가득 참 — 클라우드에는 올라감
        #   '__capdk' = 본 데이터만 못 쓰고 작은 칸(«본 줄» 기록 · 올린 양)은 쓸 수 있는 상태.
        #   진짜 기기도 그렇다 — 본 데이터는 고칠수록 자라 넘치고, 같은 길이로 바뀌는 작은 칸은 들어간다.
        #   10 은 이 틈에 «본 줄»만 앞서 저장돼, 다시 열 때 옛 저장소 값으로 클라우드를 되덮는 길을 본다.
        a.evaluate("() => { sessionStorage.removeItem('__cap'); sessionStorage.setItem('__capdk', '1'); return 1; }")
        a.wait_for_timeout(500)
        a.evaluate("() => { window.__L.setKioskNote('가득 2'); return 1; }")
        t7 = time.time()
        while time.time() < t7 + 40 and cloud_note() != "가득 2":
            ST.spin([a], 1)
        ck("이 기기엔 못 써도 클라우드에는 올라감", cloud_note() == "가득 2", "%r · %.0f초" % ((cloud_note() or "")[:6], time.time() - t7))
        ok7 = ST.until(a, "() => window.__L._saveState === 'saved' && !window.__L._saveFail", 12)
        ck("클라우드에 다 올라갔으면 «저장됨» · 빨간 띠 없음(§8-318)", ok7 and a.evaluate("() => { var b = document.getElementById('__his_store_banner'); return !b || b.getAttribute('data-kind') !== 'fail'; }"),
           a.evaluate("() => { var b = document.getElementById('__his_store_banner'); return [window.__L._saveState, !!window.__L._saveFail, b ? b.getAttribute('data-kind') : '띠 없음']; }"))
        real2 = a.evaluate("() => { try { return JSON.parse(window.__ogGet('his-sys-v4')).kioskNote.slice(0, 4); } catch (e) { return 'x'; } }")
        ov2 = a.evaluate("() => { try { return JSON.parse(localStorage.getItem('his-sys-v4')).kioskNote; } catch (e) { return 'x'; } }")
        ck("이 기기 저장소는 그대로(가득) · 이 기기의 읽기는 최신 값", real2 == "가득 1" and ov2 == "가득 2", "저장소 %r · 읽기 %r" % (real2, ov2))
        ck("«본 줄» 기록(__his_rows)을 지움 — 다시 열 때 줄을 다시 받게", a.evaluate("() => window.__ogGet('__his_rows') === null"))

        # 8 다른 기기가 고친 것 · 9 가만히
        cb, b = device(br, port, "PC2", data, {})
        boot(b)
        b.wait_for_timeout(3000)
        b.evaluate("() => { window.__L.setTestName('store9', '다른 기기 이름'); return 1; }")
        t8 = time.time()
        okA = ST.until(a, "() => ((window.__L.state.data.testNames || {}).store9) === '다른 기기 이름'", 60)
        ck("가득 찬 기기도 다른 기기에서 고친 것을 받음", okA, "%.0f초" % (time.time() - t8))
        a.evaluate("() => { window.__L.setKioskNote('가득 3'); return 1; }")
        t8b = time.time()
        while time.time() < t8b + 40 and cloud_note() != "가득 3":
            ST.spin([a, b], 1)
        ck("가득 찬 기기의 새 수정이 올라가고 다른 기기 것을 되덮지 않음", cloud_note() == "가득 3" and cloud_tn() == "다른 기기 이름",
           "메모 %r · 다른 기기 이름 %r" % (cloud_note(), cloud_tn()))
        okB = ST.until(b, "() => window.__L.state.data.kioskNote === '가득 3'", 60)
        ck("다른 기기에 뜸", okB)
        last_n, last_t, cap9 = -1, time.time(), time.time() + 80
        while time.time() < cap9:
            n = cloud.count("push", 0)
            if n != last_n:
                last_n, last_t = n, time.time()
            if time.time() - last_t >= 16:
                break
            ST.spin([a, b], 1)
        t9 = cloud.now()
        ST.spin([a, b], 40)
        ck("가득 찬 채 가만히 40초 — 보내기 0 · 받기 0", cloud.count("push", t9) == 0 and cloud.count("pull", t9) == 0,
           "보내기 %d · 받기 %d" % (cloud.count("push", t9), cloud.count("pull", t9)))

        # 10 가득 찬 채 다시 열기
        seen10 = set()
        a.reload(wait_until="domcontentloaded")
        t10a, ok10 = time.time(), False
        while time.time() < t10a + 70:
            seen10.add((cloud_note() or "")[:4])
            try:
                if not a.evaluate("() => !!window.__L"):
                    a.evaluate(ST.FIBER)
                ok10 = bool(a.evaluate("() => !!(window.__L &&window.__L.state.data.kioskNote === '가득 3' && ((window.__L.state.data.testNames || {}).store9) === '다른 기기 이름')"))
            except Exception:
                ok10 = False
            if ok10 and time.time() > t10a + 25:
                break
            ST.spin([a, b], 0.25)
        if not ok10:
            boot(a)
        ck("가득 찬 채 다시 열 때 옛 저장소 값으로 클라우드를 되덮지 않음", "가득 1" not in seen10, "클라우드 메모가 거친 값 %s" % sorted(seen10))
        ck("가득 찬 채 다시 열어도 클라우드의 최신 값으로 뜸", ok10,
           a.evaluate("() => [window.__L.state.data.kioskNote, (window.__L.state.data.testNames || {}).store9]"))
        a.wait_for_timeout(3000)
        a.evaluate("() => { window.__L.setKioskNote('가득 4'); return 1; }")
        t10 = time.time()
        while time.time() < t10 + 40 and cloud_note() != "가득 4":
            ST.spin([a, b], 1)
        ck("다시 연 뒤 고친 것도 올라가고 되덮지 않음", cloud_note() == "가득 4" and cloud_tn() == "다른 기기 이름",
           "메모 %r · 다른 기기 이름 %r" % (cloud_note(), cloud_tn()))

        # 11 자리가 나면 다시 이 기기에 씀
        a.evaluate("() => { sessionStorage.removeItem('__cap'); sessionStorage.removeItem('__capdk'); return 1; }")
        a.evaluate("() => { window.__L.setKioskNote('여유 5'); return 1; }")
        a.wait_for_timeout(3000)
        real5 = a.evaluate("() => { try { return JSON.parse(window.__ogGet('his-sys-v4')).kioskNote; } catch (e) { return 'x'; } }")
        same5 = a.evaluate("() => window.__ogGet('his-sys-v4') === localStorage.getItem('his-sys-v4')")
        ck("자리가 나면 다시 이 기기에 저장 · 읽기와 저장소가 같음", real5 == "여유 5" and same5, "%r · %s" % (real5, same5))
        t11 = time.time()
        while time.time() < t11 + 40 and cloud_note() != "여유 5":
            ST.spin([a, b], 1)
        ck("그것도 클라우드에 올라감", cloud_note() == "여유 5")

        # 12 옛 판이 «본 줄» 기록만 남긴 기기(본 데이터는 못 씀 · 사파리) — 새 판으로 열어도 클라우드를 비우지 않음
        #    다른 기기는 모두 꺼 둔다(되살려 줄 기기가 없는 때). 본 데이터 없음 · 옛 작은 본 데이터 두 가지.
        rows12 = a.evaluate("() => window.__ogGet('__his_rows')")
        errs = a._errs + b._errs
        ca.close(); cb.close()
        _, c0 = cloud_data()
        n0 = len(c0.get("records") or [])
        for tag, d12 in (("본 데이터 없음", None), ("옛 작은 본 데이터", seed(old))):
            cc, c = device(br, port, "IP", d12, {"__his_rows": rows12 or "{}"})
            seen12, t12 = set(), time.time()
            while time.time() < t12 + 40:
                _, cd = cloud_data()
                seen12.add((len(cd.get("records") or []), (cd.get("kioskNote") or "")[:4], cloud_tn()))
                ST.spin([c], 0.5)
            boot(c)
            ok12 = c.evaluate("() => !!(window.__L && window.__L.state.data.kioskNote === '여유 5')")
            bad = sorted(x for x in seen12 if x != (n0, "여유 5", "다른 기기 이름"))
            ck("«본 줄» 기록만 남은 기기(%s)를 새 판으로 열어도 클라우드를 비우거나 되덮지 않음 · 최신 값으로 뜸" % tag,
               bool(rows12) and not bad and ok12, "기록 %s · 클라우드가 거친 값 %s · 기기 %s" % (bool(rows12), bad[:3], ok12))
            errs += c._errs
            cc.close()
        ck("JS 오류 없음", not errs, errs[:2])
        br.close()
    httpd.shutdown()
    print("-" * 62)
    if all(res):
        print("  %d항목 전부 통과" % len(res))
        return 0
    print("  %d항목 중 실패 %d건 — CLAUDE.md §8-278 · §8-279 를 보세요." % (len(res), res.count(False)))
    return 1


if __name__ == "__main__":
    sys.exit(main())
