// [감사 2026-09-01] v33.126 시점 대조: 앱의 발송 판정 코드(_writeAlertBlock·alertBlock 기록부)가 이 서버 코드 커밋(4d82e4a) 시점과 바이트 단위 동일 — 규칙 변경 없음, 재배포 불필요.
import { createClient } from "https://esm.sh/@supabase/supabase-js@2";

const SB_URL = Deno.env.get("SUPABASE_URL")!;
const SB_KEY = Deno.env.get("SB_SERVICE_KEY") || Deno.env.get("SUPABASE_SERVICE_ROLE_KEY") || "";
const SOLAPI_KEY = Deno.env.get("SOLAPI_API_KEY") ?? "";
const SOLAPI_SECRET = Deno.env.get("SOLAPI_API_SECRET") ?? "";
const SENDER = Deno.env.get("SOLAPI_SENDER") ?? "";
const PFID = Deno.env.get("SOLAPI_PFID") ?? "";
const TEMPLATE_ID = Deno.env.get("SOLAPI_TEMPLATE_ID") ?? "";

const KDAY = ["일", "월", "화", "수", "목", "금", "토"];
// 학부모 번호 칸에서 휴대전화 번호 하나만 꺼냄 — 번호가 둘이거나 메모가 섞여도 첫 번호로
const phoneOf = (s: string) => {
  const t = String(s || "").replace(/\+?82[-.\s)]*\(?0?\)?(?=1[016789])/g, "0");
  const m = t.match(/(?<!\d)01[016789][-.\s)]*\d{3,4}[-.\s]*\d{4}(?!\d)/);
  return m ? m[0].replace(/\D/g, "") : "";
};
// 한 반에서 이만큼 넘게 안 왔는데 그 반 등원이 하나도 없으면, 안 온 것이 아니라 기록이 늦는 것으로 보고 이번 차례는 미룸
// (키오스크 끊김 · 휴강이나 공휴일을 안 넣은 날). 한 명이라도 찍히면 다음 차례에 나머지에게 나감.
const HOLD_MIN = 3;
// 수업 시작 1분 뒤부터 봄(원장님 12-31). 40초는 등하원 화면의 기록이 서버에 닿는 시간 — 바깥에서 일찍 불러도 막 시작한 반엔 안 감
const WAIT_MIN = 100 / 60;
// 학원 전체에 QUIET_MIN 분 안의 등원 · 하원 기록이 하나도 없으면 태블릿이 꺼졌거나 끊긴 것일 수 있어, 시작 SLOW_MIN 분 뒤(예전 때)까지 기다림
const QUIET_MIN = 15, SLOW_MIN = 10;
// 이보다 이른 시작 시각은 잘못 적은 것으로 보고 그 반은 안 봄(오후 6:30 을 «6:30»으로 적은 칸)
const EARLY_MIN = 8 * 60;

// ════════════════════════════════════════════════════════════════
//  발송 판정 규칙 — 앱(index.html)과 반드시 같아야 하는 부분
//  ⚠ 앱에서 이 규칙을 바꾸면 여기도 같이 바꿔야 합니다.
//    _check/his-check.py 의 R6 규칙이 누락을 잡아 줍니다.
//
//  이중 안전망: 앱이 매일 data.alertBlock[날짜] 에 «오늘 보내면 안 되는 학생»을
//  미리 적어 둡니다. 서버는 자기 판정에 더해 이 명부를 추가로 뺍니다.
//  명부는 «빼기»만 하므로, 앱이 안 돌았어도 과발송 방향으로는 절대 가지 않습니다.
// ════════════════════════════════════════════════════════════════

const toMin = (hm: string) => {
  const p = String(hm || "").trim().match(/^([01]?\d|2[0-3]):([0-5]\d)$/);   // «오후 6:30» · «18:» 처럼 못 알아보는 글은 없는 것으로
  return p ? parseInt(p[1], 10) * 60 + parseInt(p[2], 10) : null;
};

// 날짜 표기 정규화 — 구분자(. - /) 통일 + 월·일 0 채움
function normDate(s: string): string {
  const p = String(s || "").replace(/[-/]/g, ".").trim().split(".");
  if (p.length < 3) return "";
  const y = parseInt(p[0], 10), m = parseInt(p[1], 10), d = parseInt(p[2], 10);
  if (!(y > 0) || !(m > 0) || !(d > 0)) return "";
  return y + "." + String(m).padStart(2, "0") + "." + String(d).padStart(2, "0");
}

// 등원 시작 전 학생(접수대기 / 시작일이 아직 안 온 신규 등록생) — 앱 _notStarted
function notStarted(stu: any, todayStr: string): boolean {
  if (!stu) return false;
  if (stu.pending) return true;
  const sd = normDate(stu.startPlan || stu.registeredAt || "");
  if (!sd) return false;
  const td = normDate(todayStr);
  if (!td) return false;
  return sd > td;
}

// 날짜별 수업 오버레이 — 앱 _sessOv (휴강 off / 보강 start·end)
function sessOv(data: any, cid: string, dateStr: string): any {
  const m = (data && data.sessions) || {};
  const e = m[cid + "|" + dateStr];
  if (!e || e.del) return null;
  return e;
}

// 그 학생만 다른 날·다른 시간으로 잡힌 보강 — 앱 _mkupOf
function hasMakeup(data: any, sid: string, dateStr: string): boolean {
  const m = (data && data.mkup) || {};
  const e = m[sid + "|" + dateStr];
  return !!(e && !e.del);
}

function classStart(data: any, c: any, w: number, dateStr: string): string {
  if (!c) return "";
  const ov = sessOv(data, c.id, dateStr);
  if (ov) {
    if (ov.off) return "";          // 이번만 휴강 → 수업 없음
    if (ov.start) return ov.start;  // 보강으로 시간 이동
  }
  const day = KDAY[w];
  const sc = c.schedule || {};
  const days = (sc.days && sc.days.length) ? sc.days : null;
  const hasNum = (sc[w] != null && sc[w] !== "");
  if (days) { if (days.indexOf(day) < 0) return ""; } else if (!hasNum) { return ""; }
  if (sc.times && sc.times[day] && sc.times[day].start) return sc.times[day].start;
  if (sc[w]) return sc[w];
  if (c.startTime) return c.startTime;
  return "";
}

function classEnd(data: any, c: any, w: number, dateStr: string): string {
  if (!c) return "";
  const ov = sessOv(data, c.id, dateStr);
  if (ov) {
    if (ov.off) return "";
    if (ov.end) return ov.end;
  }
  const day = KDAY[w];
  const sc = c.schedule || {};
  const days = (sc.days && sc.days.length) ? sc.days : null;
  const hasNum = (sc[w] != null && sc[w] !== "");
  if (days) { if (days.indexOf(day) < 0) return ""; } else if (!hasNum) { return ""; }
  if (sc.times && sc.times[day] && sc.times[day].end) return sc.times[day].end;
  if (sc.end) return sc.end;
  if (c.endTime) return c.endTime;
  return "";
}

// 휴원일 — 앱 _cdClosed (배열·객체 두 형식 모두)
function closedOn(data: any, dateStr: string): boolean {
  const cd = data && data.closedDays;
  if (Array.isArray(cd)) return cd.indexOf(dateStr) >= 0;
  if (cd && typeof cd === "object") { const e = cd[dateStr]; return !!(e && e.v === 1); }
  return false;
}

// 앱이 미리 적어 둔 «오늘 보내면 안 되는» 명부
function alertBlock(data: any, dateStr: string): { closed: boolean; sids: Record<string, number> } {
  const out = { closed: false, sids: {} as Record<string, number> };
  const ab = ((data && data.alertBlock) || {})[dateStr];
  if (!ab) return out;
  if (ab.closed) out.closed = true;
  if (Array.isArray(ab.sids)) ab.sids.forEach((s: string) => { out.sids[s] = 1; });
  return out;
}

// 발송 대상 산출 — 순수 함수(테스트 가능)
function pickTargets(data: any, dateStr: string, w: number, nowMin: number) {
  if (closedOn(data, dateStr)) return { closed: true, targets: [] as any[], noPhone: [] as string[], held: 0 };
  const blk = alertBlock(data, dateStr);
  if (blk.closed) return { closed: true, targets: [] as any[], noPhone: [] as string[], held: 0 };
  const ck = data.checkins || {};
  const excused = data.noShowExcused || {};
  const targets: { sid: string; name: string; phone: string }[] = [];
  const noPhone: string[] = [];                 // 학부모 번호가 없는 학생 — 알림톡은 못 보내고 히즈클래스 알림만
  let held = 0, wait = 0;
  const nowM = Math.floor(nowMin);
  let quiet = true;                             // 태블릿이 살아 있다는 표시(가까운 등원 · 하원 기록)가 없음
  for (const k in ck) {
    if (!k.endsWith("|" + dateStr) || !ck[k] || ck[k].del) continue;
    const a = toMin(ck[k].in), b = toMin(ck[k].out);
    if ((a != null && a >= nowM - QUIET_MIN) || (b != null && b >= nowM - QUIET_MIN)) { quiet = false; break; }
  }
  for (const c of (data.classes || [])) {
    const start = classStart(data, c, w, dateStr);
    if (!start) continue;                       // 수업 없음 · 휴강
    const startM = toMin(start);
    if (startM == null || startM < EARLY_MIN || nowMin < startM + WAIT_MIN) continue;
    let endM = toMin(classEnd(data, c, w, dateStr));
    if (endM == null || endM <= startM) endM = startM + 120;
    if (Math.floor(nowMin) > endM) continue;
    const mine: { sid: string; name: string; phone: string }[] = [];
    const bare: string[] = [];
    let first = 9999, last = -1;                // 이 반의 첫 등원 · 마지막 등원(분)
    let came = 0;
    for (const stu of (c.students || [])) {
      if (!stu || !stu.id) continue;
      const key = stu.id + "|" + dateStr;
      const r = ck[key];
      if (r && r.in && !r.del) {                // 이미 등원
        came++;
        const a = toMin(r.in);
        if (a != null) { first = Math.min(first, a); last = Math.max(last, a); }
        continue;
      }
      if (stu.withdrawn || stu.pending) continue;
      if (notStarted(stu, dateStr)) continue;
      if (blk.sids[stu.id]) continue;           // 앱이 미리 뺀 학생
      if (hasMakeup(data, stu.id, dateStr)) continue;  // 그날 개인 보강
      if (excused[key] && !excused[key].del) continue;  // 결석 예정
      const phone = phoneOf((stu.intake || {}).parentContact || "");
      if (!phone) { bare.push(stu.id); continue; }
      mine.push({ sid: stu.id, name: stu.name, phone });
    }
    if (!came && mine.length >= HOLD_MIN) { held += mine.length; continue; }
    const miss = mine.length + bare.length;
    if (!miss) continue;
    if (quiet && nowMin < startM + SLOW_MIN) { wait += miss; continue; }
    // 정각 전에 아무도 안 찍힌 반에서 기록이 이어지는 중이면(줄 서서 찍거나 선생님이 한 명씩 누르는 중) 1분 넘게 새 기록이 없을 때까지 기다림 · 길어도 첫 기록 10분 뒤까지
    if (came && first >= startM && came + miss >= HOLD_MIN && last >= nowM - 1 && last <= nowM + 5 && nowM < first + SLOW_MIN) { wait += miss; continue; }
    targets.push(...mine);
    if (came || miss < HOLD_MIN) noPhone.push(...bare); else held += bare.length;
  }
  return { closed: false, targets, held, wait, noPhone };
}

// ════════════════════════════════════════════════════════════════

function kstNow() {
  const t = new Date(Date.now() + 9 * 3600 * 1000);
  const y = t.getUTCFullYear(), m = t.getUTCMonth() + 1, d = t.getUTCDate();
  return { dateStr: `${y}.${String(m).padStart(2, "0")}.${String(d).padStart(2, "0")}`, w: t.getUTCDay(), nowMin: t.getUTCHours() * 60 + t.getUTCMinutes() + t.getUTCSeconds() / 60 };
}
async function hmac(msg: string, secret: string) {
  const key = await crypto.subtle.importKey("raw", new TextEncoder().encode(secret), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  const sig = await crypto.subtle.sign("HMAC", key, new TextEncoder().encode(msg));
  return Array.from(new Uint8Array(sig)).map((b) => b.toString(16).padStart(2, "0")).join("");
}
async function sendAlimtalk(to: string, studentName: string) {
  const date = new Date().toISOString();
  const salt = crypto.randomUUID();
  const signature = await hmac(date + salt, SOLAPI_SECRET);
  const auth = `HMAC-SHA256 apiKey=${SOLAPI_KEY}, date=${date}, salt=${salt}, signature=${signature}`;
  const smsText = `[히즈어학원] ${studentName} 학생이 수업 시간이 지났는데 아직 등원하지 않았습니다. 확인 부탁드립니다.`;
  const body = { message: { to, from: SENDER, text: smsText, kakaoOptions: { pfId: PFID, templateId: TEMPLATE_ID, variables: { "#{학생이름}": studentName }, disableSms: false } } };
  const res = await fetch("https://api.solapi.com/messages/v4/send", { method: "POST", headers: { Authorization: auth, "Content-Type": "application/json" }, body: JSON.stringify(body), signal: AbortSignal.timeout(10000) });
  return { ok: res.ok, status: res.status, text: await res.text() };
}

const json = (o: unknown, status = 200) => new Response(JSON.stringify(o), { status, headers: { "Content-Type": "application/json" } });
let lastRun = 0;

// 예약 작업(cron his-noshow-alert)이 매분 돌고, DB 의 lec__ns_go() 가 «지금 볼 때»라고 하면 그 분 45초쯤 부름
//   (수업 시작 1 ~ 3분 뒤 · 10분 뒤 · 누가 방금 찍었을 때 · 수업 중 10분마다). 답에는 숫자만 — 학생 표시나 번호는 넣지 않음.
// 미등원이면 둘 다 보냄: 학부모 알림톡(하루 한 번 = noshow_alerts) + 히즈클래스 알림(하루 한 번 = lec__ns_put 의 줄).
Deno.serve(async () => {
  if (Date.now() - lastRun < 40000) return json({ ok: true, again: true });  // 40초 안에 또 부르면 쉼(예약은 1분 간격)
  lastRun = Date.now();
  if (!SOLAPI_KEY) return json({ ok: false, why: "send key" }, 500);

  const sb = createClient(SB_URL, SB_KEY);
  const { data: row, error } = await sb.from("app_state").select("data").eq("id", "main").single();
  if (error || !row) { console.error("noshow: read fail", error && error.message); return json({ ok: false, why: "read" }, 500); }
  const { dateStr, w, nowMin } = kstNow();
  const p = pickTargets(row.data || {}, dateStr, w, nowMin);
  if (p.closed) return json({ ok: true, date: dateStr, closed: true });

  // 히즈클래스 알림 먼저(한 번에 · 이미 넣은 학생은 DB 가 거름) — 실패해도 알림톡은 그대로 보냄
  const sids = [...new Set([...p.targets.map((t) => t.sid), ...p.noPhone])];
  let app = 0, push: Promise<unknown> | null = null;
  const here = new Set<string>();               // 그 사이 등원한 학생(DB 가 다시 봄) → 알림톡도 안 보냄
  for (let n = 0; sids.length && n < 3; n++) {  // 못 넣으면 두 번 더(다음 차례엔 이 함수가 안 불릴 수 있음)
    app = -1;
    try {
      const a = await sb.rpc("lec__ns_put", { p_sids: sids });
      if (!a.error) { app = (a.data && a.data.add) || 0; for (const s of ((a.data && a.data.came) || [])) here.add(s); break; }
      console.error("noshow: app fail", a.error.code);
    } catch (_e) { console.error("noshow: app fail"); }
    await new Promise((r) => setTimeout(r, 700));
  }
  // 바로 폰으로(알림톡이 다 나가기를 기다리지 않음 · 못 불러도 매분 도는 일이 다음 정각에 보냄)
  if (app > 0) push = fetch(SB_URL + "/functions/v1/lec-push", { method: "POST", headers: { "Content-Type": "application/json", "x-region": "ap-northeast-2" }, body: "{}", signal: AbortSignal.timeout(20000) }).then((r) => r.text()).catch(() => null);

  let sent = 0, already = 0, failed = 0, unsure = 0;
  for (const t of p.targets) {
    if (here.has(t.sid)) continue;
    const k = t.sid + "|" + dateStr;
    const ex = await sb.from("noshow_alerts").select("alert_key").eq("alert_key", k).limit(1);
    if (ex.error) { failed++; continue; }
    if (ex.data && ex.data.length > 0) { already++; continue; }
    const ins = await sb.from("noshow_alerts").insert({ alert_key: k }).select();  // 두 번 가지 않게 먼저 적음
    if (ins.error) { if (ins.error.code === "23505") already++; else { failed++; console.error("noshow: mark fail", ins.error.code); } continue; }
    let r: { ok: boolean; status: number; text: string } | null = null;
    try { r = await sendAlimtalk(t.phone, t.name); } catch (_e) { r = null; }
    if (r && r.ok) { sent++; continue; }
    if (!r || [408, 502, 504].includes(r.status)) { unsure++; console.error("noshow: no answer"); continue; }  // 갔는지 모름 → 두 번 가지 않게 그대로 둠
    failed++;                                                             // 확실히 안 감 → 표시를 지워 다음 차례에 다시
    let code = ""; try { code = String(JSON.parse(r.text).errorCode || ""); } catch (_e) { /* 글이 아님 */ }
    console.error("noshow: send fail", r.status, code);
    for (let n = 0; n < 2; n++) { const del = await sb.from("noshow_alerts").delete().eq("alert_key", k); if (!del.error) break; console.error("noshow: unmark fail"); }
  }
  if (push) await push;
  return json({ ok: true, date: dateStr, checked: p.targets.length, sent, already, failed, unsure, app, came: here.size, held: p.held, wait: p.wait, noPhone: p.noPhone.length });
});
