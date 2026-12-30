# -*- coding: utf-8 -*-
"""VC1 선생님 쪽 «히즈톡»(12-10) 시험 — 관리 앱 «질문» 가름 · 대화 화면 + 히즈북스 «오늘» 알약.

실행: py -3 _check/class_vc1_t_e2e.py [admin] [그사이] [idx] [wk] [shots=<폴더>]
  admin = class-admin.html?demo=1(흉내 서버 class-mock.js) · Chromium 1280 · 원장님(benjamin) · 담당 선생님(joey)
  그사이 = 가정이 답을 기다리지 않고 이어 쓴 글이 화면에 없는 채로 답 · 확인했어요 · 마무리를 누름(12-30) · Chromium 1280
  idx   = index.html(히즈북스) · supabase.co 로 가는 요청을 모두 이 파일이 가로채 가짜 답(실제 서버에 아무것도 안 보냄)
  wk    = admin 을 WebKit 1280 으로 한 번 더(웹킷 자물쇠는 부르는 쪽이 잡음)
  환경 변수 HIS_CLASS_PORT · HIS_CLASS_OUT 으로 포트 · 출력 폴더를 바꿈(class_serve 와 같음)
가짜 이름만 씀(class-mock 시연 학생 · 가상 A반).
"""
import sys, os, re, json, time, base64, threading, functools, http.server, socketserver, datetime

sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding='utf-8')
from playwright.sync_api import sync_playwright
from class_serve import Serve, ORIGIN, REPO, out

ARGS = [a for a in sys.argv[1:]]
ONLY = set(a for a in ARGS if '=' not in a) or {'admin', '그사이', 'idx'}
SHOTS = next((a.split('=', 1)[1] for a in ARGS if a.startswith('shots=')), '')
BASE = ORIGIN + '/class-admin.html'
RES = []


def check(tag, name, cond, detail=''):
    ok = bool(cond)
    RES.append((ok, tag, name))
    print(('ok  ' if ok else 'FAIL') + ' [%s] %s' % (tag, name) + ('' if ok else '  · ' + str(detail)[:900]), flush=True)


def wait_js(pg, js, arg=None, timeout=15000):   # 바쁜 컴퓨터의 WebKit 은 새로 그리는 데 6초를 넘길 때가 있음
    try:
        pg.wait_for_function(js, arg=arg, timeout=timeout)
        return True
    except Exception:
        return False


def shot(pg, name, sel=None):
    if not SHOTS:
        return
    os.makedirs(SHOTS, exist_ok=True)
    p = os.path.join(SHOTS, name)
    pg.wait_for_timeout(500)  # 왼쪽 메뉴 바탕 미끄러짐(240ms)이 끝난 뒤
    if sel:
        pg.locator(sel).first.screenshot(path=p)
    else:
        pg.screenshot(path=p)


# ───────────────────────────────────────────── 관리 앱(class-admin.html · 흉내 서버)

def goto(pg, q):
    pg.goto(BASE + q)
    pg.wait_for_selector('nav.tabs', timeout=20000)


def reset(pg, q):
    goto(pg, q)
    pg.evaluate("() => LecMock.reset()")
    goto(pg, q)


VO = "() => { var v = document.querySelector('.vo'); return v ? v.innerText : ''; }"
ITEMS = "() => Array.prototype.map.call(document.querySelectorAll('.vlist .vi'), function (b) { return { id: b.getAttribute('data-q'), on: b.classList.contains('on'), t: b.innerText.replace(/\\s+/g, ' ').trim() }; })"
DET = "() => { var a = document.querySelector('.vdet article'); return a ? { id: a.getAttribute('data-vo'), t: a.innerText.replace(/\\s+/g, ' ').trim() } : null; }"


def db(pg):
    return pg.evaluate("() => { var k = Object.keys(localStorage).filter(function (x) { return /lec/i.test(x) && localStorage.getItem(x).indexOf('\"voice\"') >= 0; })[0]; return k ? JSON.parse(localStorage.getItem(k)) : null; }")


def row_of(pg, name):
    # 12-10 합치기: 흉내 표 d.voice = 학생 흉내와 같은 납작한 줄(처음 글 parent null · 이어진 줄 parent = 처음 글 id)
    # → 처음 글에 thread(처음 글 + 이어진 줄 · 시각 차례)를 붙여 옛 꼴로 돌려줌
    d = db(pg) or {}
    rows = d.get('voice') or []
    for x in rows:
        if x.get('sname') == name and not x.get('parent') and 'thread' not in x:
            kids = sorted([y for y in rows if y.get('parent') == x.get('id') and not y.get('gone')], key=lambda y: y.get('at') or '')
            r = dict(x)
            r['thread'] = [{'id': t.get('id'), 'staff': bool(t.get('staff')), 'body': t.get('body'), 'at': t.get('at'),
                            'by': t.get('by') if t.get('staff') else None, 'cid': t.get('cid')} for t in [x] + kids]
            return r
        if x.get('sname') == name and 'thread' in x:
            return x
    return None


def seg_has(pg, t):
    return wait_js(pg, "(t) => { var e = document.querySelector('.vseg'); return !!e && e.innerText.replace(/\\s+/g, ' ').indexOf(t) >= 0; }", t)


def pick(pg, name):
    pg.locator('.vlist .vi', has_text=name).first.click()
    return wait_js(pg, "(n) => { var a = document.querySelector('.vdet .vnm'); return !!a && a.textContent === n; }", name)


def suite_admin(pg, tag):
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    reset(pg, '?demo=1')
    # «오늘» 카드
    wait_js(pg, "() => !!document.querySelector('[data-act=todoVoice]')", timeout=8000)
    tv = pg.locator('[data-act=todoVoice]')
    check(tag, '오늘 카드 «답을 기다리는 히즈톡» 있음(원장님)', tv.count() == 1)
    t = tv.first.inner_text() if tv.count() else ''
    check(tag, '오늘 카드 숫자 3 · 늦은 히즈톡 1개', '답을 기다리는 히즈톡' in t and '3' in t and '늦은 히즈톡 1개' in t, t)
    shot(pg, 't_today_card.png', '[data-act=todoVoice]')
    tv.first.click()
    ok = wait_js(pg, "() => !!document.querySelector('.vseg .vsg.on[data-v=v]') && !!document.querySelector('.vmail')")
    check(tag, '오늘 카드 → 질문 화면 «히즈톡» 가름', ok)
    seg = pg.locator('.vseg').inner_text().replace('\n', ' ')
    check(tag, '가름 글 «수업 질문 N | 히즈톡 3»', re.search(r'수업 질문 \d+', seg) and '히즈톡 3' in seg, seg)
    st = pg.evaluate("() => { var b = document.querySelector('.vsg.on'); var c = getComputedStyle(b); return [c.borderBottomWidth, c.borderBottomColor, c.color]; }")
    check(tag, '고른 쪽 딥그린 밑줄 2px', st[0] == '2px' and st[1] == 'rgb(12, 70, 49)', st)
    it = pg.evaluate(ITEMS)
    check(tag, '목록 6줄 · 새 글이 맨 위(김하늘)', len(it) == 6 and '김하늘' in it[0]['t'], it)
    lw = pg.evaluate("() => Math.round(document.querySelector('.vlist').getBoundingClientRect().width)")
    check(tag, '왼쪽 목록 200px', lw == 200, lw)
    check(tag, '들어올 때 고른 대화 = 기다리는 가장 새 글(김하늘)', it and it[0]['on'], it[:2])
    check(tag, '목록 줄 작은 글 «반 · 보호자 · 때»(12-29 종류 이름표 뺌)', it and it[0]['t'].startswith('고1 A반 · 보호자 ·'), it[:1])
    bad = [x['t'] for x in it if '늦음' in x['t']]
    check(tag, '늦은 글 꼬리표 «늦음» = 이바다만(원장님)', len(bad) == 1 and '이바다' in bad[0], bad)
    boss = [x['t'] for x in it if '원장님만' in x['t']]
    check(tag, '원장님만 종류 꼬리표 3줄(한겨울 · 박구름 · 최새봄)', len(boss) == 3, boss)
    # 처음 봄
    ok = wait_js(pg, "() => { var k = Object.keys(localStorage).filter(function (x) { return localStorage.getItem(x).indexOf('\"voice\"') >= 0; })[0]; if (!k) return false; var d = JSON.parse(localStorage.getItem(k)); return d.voice.some(function (x) { return x.sname === '김하늘' && !!x.seen_at; }); }")
    check(tag, '그린 대화 = 서버에 처음 봄(seen) 찍힘', ok)
    # 오른쪽 대화
    d = pg.evaluate(DET)
    check(tag, '대화 머리 «이름 · 반 · 보호자라고 고름 · 기기»', d and '김하늘' in d['t'] and '고1 A반 · 보호자라고 고름 · 아이폰' in d['t'], d)
    btn = pg.evaluate("() => Array.prototype.map.call(document.querySelectorAll('.vdh button'), function (b) { return b.textContent; })")
    check(tag, '머리 단추 [확인했어요] [마무리] + 원장님 숨기기 · 7일 쉬게', btn[:2] == ['확인했어요', '마무리'] and '숨기기' in btn and '7일 쉬게' in btn, btn)
    bb = pg.evaluate("() => { var l = document.querySelector('.vm.l .vbb'); var c = getComputedStyle(l); return [c.backgroundColor, document.querySelector('.vm.l').getBoundingClientRect().left - document.querySelector('.vchat').getBoundingClientRect().left, c.borderTopWidth + ' ' + c.borderTopStyle + ' ' + c.borderTopColor]; }")
    # 12-10 합치기: 가정 말풍선이 바탕 크림과 거의 같아 흐림 → 흰 바탕 + 테 1px #E6DCBF
    check(tag, '가정 말풍선 왼쪽 · 판 색 #FEFCF6 + 테 1px #E6DCBF', bb[0] == 'rgb(254, 252, 246)' and bb[1] < 2 and bb[2] == '1px solid rgb(230, 220, 191)', bb)
    chips = pg.evaluate("() => Array.prototype.map.call(document.querySelectorAll('.vch'), function (b) { return b.textContent; })")
    check(tag, '보호자 글 답 칩 넷 «~습니다»', chips == ['확인했습니다, 반영하겠습니다', '전화드리겠습니다', '수업 때 말씀 나누겠습니다', '잘 받았습니다, 고맙습니다'], chips)
    ph = pg.get_attribute('.vdet textarea', 'placeholder')
    check(tag, '입력 칸 «답을 적어 주세요 · Ctrl+Enter 보내기»', ph == '답을 적어 주세요 · Ctrl+Enter 보내기', ph)
    check(tag, '아래 규칙 한 줄', '수강료 · 다른 학생 이름 · 성적' in (d or {}).get('t', ''))
    shot(pg, 't_voice_boss.png')
    # 칩 → 칸 → Ctrl+Enter 보내기(그 자리에 바로)
    pg.locator('.vch').first.click()
    v = pg.input_value('.vdet textarea')
    check(tag, '칩 누르면 칸에 채워짐(고칠 수 있음)', v == '확인했습니다, 반영하겠습니다', v)
    pg.fill('.vdet textarea', '확인했습니다, 다음 수업 때 13번 다시 짚겠습니다')
    pg.focus('.vdet textarea')
    pg.keyboard.press('Control+Enter')
    pend = wait_js(pg, "() => !!document.querySelector('.vm.r.pend') || Array.prototype.some.call(document.querySelectorAll('.vm.r .vbb'), function (b) { return b.textContent.indexOf('13번 다시') >= 0; })", timeout=1500)
    check(tag, 'Ctrl+Enter → 보낸 말풍선이 그 자리에 바로', pend)
    ok = wait_js(pg, "() => !document.querySelector('.vm.r.pend') && Array.prototype.some.call(document.querySelectorAll('.vm.r .vbb'), function (b) { return b.textContent.indexOf('13번 다시') >= 0; })")
    check(tag, '보낸 뒤 학원 말풍선(오른쪽 딥그린)으로 남음', ok)
    rc = pg.evaluate("() => { var r = Array.prototype.filter.call(document.querySelectorAll('.vm.r'), function (m) { return m.textContent.indexOf('13번 다시') >= 0; })[0]; var c = getComputedStyle(r.querySelector('.vbb')); return [c.backgroundColor, c.color, r.querySelector('.vsig').textContent]; }")
    check(tag, '학원 말풍선 새틴 초록 #184932 · 크림 글 · 서명 «원장 선생님»', rc[0] == 'rgb(24, 73, 50)' and rc[1] == 'rgb(255, 253, 246)' and rc[2].startswith('원장 선생님'), rc)
    check(tag, '보낸 뒤 칸 비움', pg.input_value('.vdet textarea') == '')
    r = row_of(pg, '김하늘')
    check(tag, '서버 줄 하나 더 · 상태 ans · cid 함께', r and len(r['thread']) == 2 and r['st'] == 'ans' and r['thread'][1].get('cid'), r and r['thread'])
    seg = pg.locator('.vseg').inner_text().replace('\n', ' ')
    check(tag, '답한 뒤 기다리는 수 2', seg_has(pg, '히즈톡 2'), pg.locator('.vseg').inner_text())
    # 실패 → 글 남음 · 다시 보내기 · 두 번 눌러도 한 줄
    pg.evaluate("() => { window.__lecVoReplyFail = true; }")
    pg.fill('.vdet textarea', '실패 시험 글')
    pg.click('.vdet .vsend')
    ok = wait_js(pg, "() => !!document.querySelector('.vm.r.fail') && document.querySelector('.vfail').textContent.indexOf('보내지 못했어요') >= 0")
    check(tag, '실패 → 흐린 말풍선 + «보내지 못했어요 · 다시 보내기»', ok, pg.evaluate(VO)[-300:])
    check(tag, '실패한 글 잃지 않음', pg.locator('.vm.r.fail .vbb').inner_text() == '실패 시험 글' if pg.locator('.vm.r.fail').count() else False)
    # 검수(12-10): 못 보낸 답은 쪽을 새로 열어도 남음(쓰던 글 남기기 o.vp → voPendLoad) · 같은 cid 라 다시 보내도 한 줄
    cid0 = pg.locator('.vm.r.fail').first.get_attribute('data-cid')
    pg.reload()
    pg.wait_for_selector('nav.tabs', timeout=20000)
    pg.evaluate("() => { window.__lecVoReplyFail = true; location.hash = '#voice'; }")
    wait_js(pg, "() => !!document.querySelector('.vlist .vi')", timeout=8000)
    pick(pg, '김하늘')
    ok = wait_js(pg, "() => { var m = document.querySelector('.vm.r.fail'); return !!m && m.querySelector('.vbb').textContent === '실패 시험 글'; }")
    check(tag, '새로 연 뒤에도 못 보낸 답이 남음(같은 cid · «다시 보내기»)', ok and pg.locator('.vm.r.fail').first.get_attribute('data-cid') == cid0 and pg.locator('[data-act=voRetry]').count() == 1, pg.evaluate(VO)[-300:])
    pg.evaluate("() => { window.__lecVoReplyFail = false; var b = document.querySelector('[data-act=voRetry]'); b.click(); }")
    pg.evaluate("() => { var b = document.querySelector('[data-act=voRetry]'); if (b) b.click(); }")
    ok = wait_js(pg, "() => !document.querySelector('.vm.r.fail') && !document.querySelector('.vm.r.pend')")
    r = row_of(pg, '김하늘')
    n = len([x for x in (r or {}).get('thread', []) if x.get('body') == '실패 시험 글'])
    check(tag, '다시 보내기(두 번 눌러도) → 서버에 한 줄', ok and n == 1, n)
    # cid 같으면 서버도 한 줄(앱이 같은 cid 로 다시 보낼 때)
    cid = 'a1b2c3d4-0000-4000-8000-00000000c1d0'
    rr = pg.evaluate("(a) => Promise.all([LecMock.staff.rpc('lec_voice_reply', { p_id: a[0], p_body: '같은 cid', p_cid: a[1] }), LecMock.staff.rpc('lec_voice_reply', { p_id: a[0], p_body: '같은 cid', p_cid: a[1] })])", [r['id'], cid])
    r = row_of(pg, '김하늘')
    check(tag, '같은 p_cid 두 번 → 서버 한 줄 · 두 번째는 again', len([x for x in r['thread'] if x.get('cid') == cid]) == 1 and rr[1].get('again') is True, rr)
    # 한글 조합 중 Ctrl+Enter
    goto(pg, '?demo=1#voice')
    wait_js(pg, "() => !!document.querySelector('.vmail')")
    pick(pg, '김하늘')
    pg.fill('.vdet textarea', '조합 시험 글')
    pg.evaluate("() => { var t = document.querySelector('.vdet textarea'); t.focus(); t.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter', ctrlKey: true, isComposing: true, bubbles: true })); }")
    time.sleep(0.4)
    before = len(row_of(pg, '김하늘')['thread'])
    pend = pg.locator('.vm.r.pend').count()
    check(tag, '조합 중 Ctrl+Enter → 아직 안 보냄', pend == 0 and pg.input_value('.vdet textarea') == '조합 시험 글', pend)
    pg.evaluate("() => { var t = document.querySelector('.vdet textarea'); t.value = '조합 시험 글자'; t.dispatchEvent(new Event('input', { bubbles: true })); t.dispatchEvent(new CompositionEvent('compositionend', { data: '자', bubbles: true })); }")
    ok = wait_js(pg, "() => Array.prototype.some.call(document.querySelectorAll('.vm.r .vbb'), function (b) { return b.textContent === '조합 시험 글자'; }) && !document.querySelector('.vm.r.pend')")
    after = row_of(pg, '김하늘')['thread']
    check(tag, '조합이 끝나면 마지막 글자까지 보냄(한 줄)', ok and len(after) == before + 1 and after[-1]['body'] == '조합 시험 글자', after[-1:])
    # 쓰다 만 답은 그 대화에
    pick(pg, '이바다')
    pg.fill('.vdet textarea', '쓰다 만 답')
    pick(pg, '김하늘')
    check(tag, '다른 대화 칸은 비어 있음', pg.input_value('.vdet textarea') == '')
    pick(pg, '이바다')
    check(tag, '쓰다 만 답은 그 대화에 남음', pg.input_value('.vdet textarea') == '쓰다 만 답')
    chips = pg.evaluate("() => Array.prototype.map.call(document.querySelectorAll('.vch'), function (b) { return b.textContent; })")
    check(tag, '학생 글 답 칩 넷 «~해요»', chips == ['확인했어요, 반영할게요', '전화할게요', '수업 때 이야기해요', '잘 받았어요, 고마워요'], chips)
    check(tag, '늦은 글 머리 줄 «늦음 · 24시간 넘게…»(원장님)', '24시간 넘게 확인도 답도 없어요' in pg.evaluate(DET)['t'])
    pg.evaluate("() => { var t = document.querySelector('.vdet textarea'); t.value = ''; t.dispatchEvent(new Event('input', { bubbles: true })); }")
    # 확인했어요
    pg.click('.vdh [data-act=voOk]')
    ok = wait_js(pg, "() => !document.querySelector('.vdh [data-act=voOk]')")
    r = row_of(pg, '이바다')
    check(tag, '[확인했어요] → 상태 ok · 단추 사라짐', ok and r['st'] == 'ok', r and r['st'])
    seg = pg.locator('.vseg').inner_text().replace('\n', ' ')
    check(tag, '확인 뒤 기다리는 수 1', seg_has(pg, '히즈톡 1'), pg.locator('.vseg').inner_text())
    # 마무리
    pg.click('.vdh [data-act=voClose]')
    ok = wait_js(pg, "() => !!document.querySelector('.vdet .vend') && !document.querySelector('.vdet textarea')")
    check(tag, '[마무리] → 입력 칸 대신 «마무리된 대화예요»', ok and row_of(pg, '이바다')['closed'] is True)
    r2 = pg.evaluate("(id) => LecMock.staff.rpc('lec_voice_reply', { p_id: id, p_body: '닫힌 뒤' })", row_of(pg, '이바다')['id'])
    check(tag, '닫힌 대화에 답 → chain', r2.get('err') == 'chain', r2)
    # 숨기기 · 7일 쉬게 · 풀기(원장님)
    pick(pg, '한겨울')
    check(tag, '열쇠 없어진 글 «앱 답을 못 볼 수 있어요 · 전화로»(원장님)', pg.locator('.vkey').count() == 1 and '전화로' in pg.locator('.vkey').inner_text())
    check(tag, '상담 원해요 «편한 때 저녁 9시 뒤»', '편한 때 저녁 9시 뒤' in pg.evaluate(DET)['t'])
    pg.click('.vdh [data-act=voMute]')
    ok = wait_js(pg, "() => !!document.querySelector('.vdh [data-act=voUnmute]')")
    m = (db(pg) or {}).get('voice_mute', {})
    check(tag, '[7일 쉬게] → «쉬게 풀기» · 서버 mute', ok and any(k.startswith('s2001') for k in m), m)
    pg.click('.vdh [data-act=voUnmute]')
    ok = wait_js(pg, "() => !!document.querySelector('.vdh [data-act=voMute]')")
    check(tag, '[쉬게 풀기] → 다시 «7일 쉬게»', ok and not (db(pg) or {}).get('voice_mute'))
    pg.click('.vdh [data-act=voHide]')
    ok = wait_js(pg, "() => Array.prototype.some.call(document.querySelectorAll('.vi'), function (b) { return b.textContent.indexOf('한겨울') >= 0 && b.textContent.indexOf('숨김') >= 0; })")
    check(tag, '[숨기기] → 목록에 «숨김» · 기다리는 수에서 빠짐', ok and seg_has(pg, '히즈톡 0'), pg.locator('.vseg').inner_text())
    pg.click('.vdh [data-act=voUnhide]')
    ok = wait_js(pg, "() => !!document.querySelector('.vdh [data-act=voHide]')") and seg_has(pg, '히즈톡 1')
    check(tag, '[숨김 풀기] → 다시 «숨기기» · 기다리는 수로 돌아옴', ok and not row_of(pg, '한겨울')['hidden'], pg.locator('.vseg').inner_text())
    # 가정이 이어 쓰면(서버: st sent · seen_at 지움) → 다시 «새 글» · 다시 처음 봄
    fam = pg.evaluate("() => window.__lecVoFamily('박구름', '한 번 더 여쭤봐도 될까요?')")
    goto(pg, '?demo=1')
    goto(pg, '?demo=1#voice')
    ok = wait_js(pg, "() => !!document.querySelector('.vmail')") and seg_has(pg, '히즈톡 2')
    it = pg.evaluate(ITEMS)
    check(tag, '가정이 이어 쓰면 맨 위 · 기다리는 수 +1', fam and ok and '박구름' in it[0]['t'] and it[0]['on'], (it[:2], pg.locator('.vseg').inner_text()))
    ok = wait_js(pg, "() => { var k = Object.keys(localStorage).filter(function (x) { return localStorage.getItem(x).indexOf('\"voice\"') >= 0; })[0]; var d = JSON.parse(localStorage.getItem(k)); return d.voice.some(function (x) { return x.sname === '박구름' && !!x.seen_at; }); }")
    check(tag, '이어 쓴 대화를 열면 처음 봄을 다시 찍음', ok)
    # 수업 질문 쪽으로
    pg.click('.vsg[data-v=q]')
    ok = wait_js(pg, "() => !document.querySelector('.vmail') && !!document.querySelector('.vsg.on[data-v=q]')")
    check(tag, '«수업 질문» 가름 → 옛 질문 화면', ok)
    body = pg.evaluate("() => document.body.innerText")
    check(tag, '화면 어디에도 «한마디» 없음', '한마디' not in body)
    check(tag, '자바스크립트 오류 0(원장님)', not errs, errs)

    # ── 담당 선생님(joey)
    errs.clear()
    reset(pg, '?demo=1&as=joey')
    wait_js(pg, "() => !!document.querySelector('[data-act=todoVoice]')", timeout=8000)
    t = pg.locator('[data-act=todoVoice]').inner_text() if pg.locator('[data-act=todoVoice]').count() else ''
    check(tag, '선생님 오늘 카드 «답을 기다리는 히즈톡 2» · 늦은 줄 없음', '2' in t and '늦은' not in t, t)
    goto(pg, '?demo=1&as=joey#voice')
    wait_js(pg, "() => !!document.querySelector('.vmail')")
    it = pg.evaluate(ITEMS)
    names = [x['t'] for x in it]
    check(tag, '선생님 목록 = 내 반에서 선생님께 온 글만 3줄', len(it) == 3 and not any('원장님만' in x or '고마워요' in x or '상담 원해요' in x for x in names) and not any(('한겨울' in x or '박구름' in x or '최새봄' in x) for x in names), names)
    check(tag, '선생님 화면에 «늦음» · «원장님만» 꼬리표 없음', not any(('늦음' in x or '원장님만' in x) for x in names), names)
    btn = pg.evaluate("() => Array.prototype.map.call(document.querySelectorAll('.vdh button'), function (b) { return b.textContent; })")
    check(tag, '선생님 머리 단추 = [확인했어요] [마무리]만', btn == ['확인했어요', '마무리'], btn)
    shot(pg, 't_voice_teacher.png')
    if SHOTS:
        nv = pg.evaluate("() => { var b = document.querySelector('.side .ni.on'); return b ? b.getAttribute('data-v') : ''; }")
        check(tag, '선생님 그림 · 왼쪽 메뉴 «질문»에 불', nv == 'qna', nv)
    pg.fill('.vdet textarea', '네, 수업 때 다시 볼게요')
    pg.click('.vdet .vsend')
    ok = wait_js(pg, "() => Array.prototype.some.call(document.querySelectorAll('.vm.r .vsig'), function (s) { return s.textContent.indexOf('Joey 선생님') === 0; }) && !document.querySelector('.vm.r.pend')")
    check(tag, '선생님 답 서명 «Joey 선생님 · 때»', ok)
    rr = pg.evaluate("() => LecMock.staff.rpc('lec_voice_mark', { p: { op: 'mute', sid: 's1001|김하늘', days: 7 } })")
    check(tag, '선생님 7일 쉬게 → forbidden(원장님만)', rr.get('err') == 'forbidden', rr)
    check(tag, '자바스크립트 오류 0(선생님)', not errs, errs)

    # ── 옛 서버(히즈톡 함수 없음)
    errs.clear()
    reset(pg, '?demo=1&novo=1')
    pg.locator('.tab[data-v=qna]').click()
    wait_js(pg, "() => !!document.querySelector('.tab.on[data-v=qna]')")
    time.sleep(0.4)
    check(tag, '옛 서버 → 가름 · 히즈톡 카드 없음 · 옛 질문 화면', pg.locator('.vseg').count() == 0 and pg.locator('[data-act=todoVoice]').count() == 0 and pg.locator('section.card.qn').count() >= 1)
    goto(pg, '?demo=1&novo=1#voice')
    time.sleep(0.6)
    check(tag, '옛 서버 #voice → 질문 화면(가름 없음)', pg.locator('.tab.on[data-v=qna]').count() == 1 and pg.locator('.vseg').count() == 0)
    check(tag, '자바스크립트 오류 0(옛 서버)', not errs, errs)


def suite_between(pg, tag):
    """12-30: 답 · 확인했어요 · 마무리 바로 앞에 목록을 한 번 더 받음 → 못 본 가정 글이 있으면 하지 않고 보여 줌"""
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    # 선생님 함수 부름을 적어 둠 · __listBad = 목록 받기만 실패 · __slow = {함수: 늦출 ms | 'hang' 답 없음 | 'err' 실패}
    LOG = """() => { const s = LecMock.staff, f = s.rpc; window.__rpc = []; window.__slow = {}; window.__listBad = false;
      s.rpc = function (fn, a) { const k = fn + (a && a.p && a.p.op ? ':' + a.p.op : ''), go = () => f.call(s, fn, a), bad = () => Promise.reject({ status: 503, message: 'Service Unavailable' }); if (/^lec_voice_/.test(fn)) window.__rpc.push(k.slice(10));
        const d = window.__slow[k]; if (d === 'hang') return new Promise(() => {}); if (d === 'err' || (fn === 'lec_voice_list' && window.__listBad)) return bad(); return d ? new Promise(r => setTimeout(r, d)).then(go) : go(); }; }"""
    HOLD = '그사이 새 글이 와서 아직 보내지 않았어요'
    TOAST = '그사이 새 글이 왔어요 · 읽고 다시 눌러 주세요'
    fam = lambda nm, t: pg.evaluate("(a) => window.__lecVoFamily(a[0], a[1])", [nm, t])
    texts = "() => Array.prototype.map.call(document.querySelectorAll('.vdet .vbb'), function (b) { return b.textContent; })"
    said = lambda t: wait_js(pg, "(t) => document.body.innerText.indexOf(t) >= 0", t)
    n_of = lambda nm, t: len([x for x in row_of(pg, nm)['thread'] if x['body'] == t])
    cls = lambda nm: row_of(pg, nm)['closed'] is True

    def calls(op):
        a = pg.evaluate("() => window.__rpc.splice(0)")
        return a[:a.index(op) + 1] if op in a else a

    def start():
        reset(pg, '?demo=1')
        goto(pg, '?demo=1#voice')
        wait_js(pg, "() => !!document.querySelector('.vmail')")
        time.sleep(0.5)
        pg.evaluate(LOG)

    # 확인했어요
    start()
    pick(pg, '이바다')
    time.sleep(0.4)
    calls('')
    f = fam('이바다', '하나 더 여쭐게요')
    pg.click('.vdh [data-act=voOk]')
    a = said(TOAST)
    b = wait_js(pg, "() => Array.prototype.some.call(document.querySelectorAll('.vdet .vbb'), function (x) { return x.textContent === '하나 더 여쭐게요'; })")
    c = calls('mark:ok')
    check(tag, '[확인했어요] 그사이 새 글 → 알림 글 · 새 글이 화면에 · 확인은 안 됨(st sent · 부름 0)', f and a and b and row_of(pg, '이바다')['st'] == 'sent' and 'mark:ok' not in c and 'list' in c, (a, b, row_of(pg, '이바다')['st'], c))
    shot(pg, 't_between_ok.png')
    pg.click('.vdh [data-act=voOk]')
    ok = wait_js(pg, "() => !document.querySelector('.vdh [data-act=voOk]')")
    c = calls('mark:ok')
    check(tag, '[확인했어요] 읽고 한 번 더 → 확인됨 · 바로 앞에 목록을 한 번 받음', ok and row_of(pg, '이바다')['st'] == 'ok' and c.count('mark:ok') == 1 and c[-2:] == ['list', 'mark:ok'], (ok, row_of(pg, '이바다')['st'], c))
    # 마무리
    f = fam('이바다', '마무리 전에 하나 더요')
    pg.click('.vdh [data-act=voClose]')
    b = wait_js(pg, "() => Array.prototype.some.call(document.querySelectorAll('.vdet .vbb'), function (x) { return x.textContent === '마무리 전에 하나 더요'; })")
    a = said(TOAST)
    c = calls('mark:close')
    check(tag, '[마무리] 그사이 새 글 → 알림 글 · 새 글이 화면에 · 닫지 않음(st sent)', f and a and b and not cls('이바다') and row_of(pg, '이바다')['st'] == 'sent' and 'mark:close' not in c and pg.locator('.vdet textarea').count() == 1, (a, b, c))
    pg.click('.vdh [data-act=voClose]')
    ok = wait_js(pg, "() => !!document.querySelector('.vdet .vend')")
    check(tag, '[마무리] 한 번 더 → 마무리됨', ok and cls('이바다'), ok)
    # 답
    pick(pg, '김하늘')
    time.sleep(0.4)
    calls('')
    f = fam('김하늘', '아, 14번도요')
    pg.fill('.vdet textarea', '13번은 이렇게 풀어요')
    pg.click('.vdet .vsend')
    a = wait_js(pg, "(t) => { var e = document.querySelector('.vm.r.fail .vfail') || document.querySelector('.vfail'); return !!e && e.textContent.indexOf(t) === 0; }", HOLD)
    btn = pg.evaluate("() => Array.prototype.map.call(document.querySelectorAll('.vfail button'), function (b) { return b.textContent; })")
    tx = pg.evaluate(texts)
    c = calls('reply')
    check(tag, '답: 그사이 새 글 → 말풍선이 남고 «아직 보내지 않았어요 [이대로 보내기] [고쳐 쓰기]» · 새 글이 화면에 · 서버에 답 0', f and a and btn == ['이대로 보내기', '고쳐 쓰기'] and '아, 14번도요' in tx and '13번은 이렇게 풀어요' in tx and n_of('김하늘', '13번은 이렇게 풀어요') == 0 and 'reply' not in c and row_of(pg, '김하늘')['st'] == 'sent', (a, btn, tx, c))
    shot(pg, 't_between_reply.png')
    pg.evaluate("() => { for (var i = 0; i < 2; i += 1) { var b = document.querySelector('[data-act=voRetry]'); if (b) b.click(); } }")
    ok = wait_js(pg, "() => !document.querySelector('.vfail') && !document.querySelector('.vm.r.pend')")
    wait_js(pg, "() => document.querySelectorAll('.vdh [data-act=voOk]').length === 0")
    r = row_of(pg, '김하늘')
    tx = pg.evaluate(texts)
    check(tag, '[이대로 보내기](두 번 눌러도) → 서버에도 화면에도 한 줄 · 상태 ans', ok and n_of('김하늘', '13번은 이렇게 풀어요') == 1 and tx.count('13번은 이렇게 풀어요') == 1 and r['st'] == 'ans', (ok, n_of('김하늘', '13번은 이렇게 풀어요'), tx, r['st']))
    # 고쳐 쓰기
    fam('김하늘', '15번도 궁금해요')
    pg.fill('.vdet textarea', '고쳐 쓸 답')
    pg.click('.vdet .vsend')
    wait_js(pg, "() => !!document.querySelector('.vfail')")
    pg.click('[data-act=voEdit]')
    ok = wait_js(pg, "() => !document.querySelector('.vfail') && document.querySelector('.vdet textarea').value === '고쳐 쓸 답'")
    check(tag, '[고쳐 쓰기] → 글이 칸으로 · 서버에 답 0', ok and n_of('김하늘', '고쳐 쓸 답') == 0, pg.input_value('.vdet textarea'))
    # 새 글이 없으면 예전 그대로
    calls('')
    pg.fill('.vdet textarea', '15번까지 답이에요')
    pg.click('.vdet .vsend')
    ok = wait_js(pg, "() => !document.querySelector('.vfail') && !document.querySelector('.vm.r.pend') && Array.prototype.some.call(document.querySelectorAll('.vm.r .vbb'), function (b) { return b.textContent === '15번까지 답이에요'; })")
    c = calls('reply')
    check(tag, '새 글이 없으면 바로 나감 · 답 앞의 목록 부름은 한 번', ok and n_of('김하늘', '15번까지 답이에요') == 1 and c == ['list', 'reply'], (ok, c))
    # 다른 대화에 온 새 글은 막지 않음
    pick(pg, '한겨울')
    time.sleep(0.4)
    fam('박구름', '다른 집의 새 글')
    pg.fill('.vdet textarea', '한겨울에게 답')
    pg.click('.vdet .vsend')
    ok = wait_js(pg, "() => !document.querySelector('.vfail') && !document.querySelector('.vm.r.pend') && Array.prototype.some.call(document.querySelectorAll('.vm.r .vbb'), function (b) { return b.textContent === '한겨울에게 답'; })")
    check(tag, '다른 집에 온 새 글은 이 답을 막지 않음', ok and n_of('한겨울', '한겨울에게 답') == 1, pg.evaluate(VO)[-300:])
    # 목록을 못 받으면 하던 대로
    start()
    pick(pg, '김하늘')
    time.sleep(0.4)
    pg.evaluate("() => { window.__listBad = true; }")
    pg.fill('.vdet textarea', '목록이 안 와도 나가는 답')
    pg.click('.vdet .vsend')
    a = wait_js(pg, "() => !document.querySelector('.vfail') && !document.querySelector('.vm.r.pend')")
    time.sleep(0.4)
    b = n_of('김하늘', '목록이 안 와도 나가는 답')
    pg.evaluate("() => { window.__listBad = false; }")
    start()
    pick(pg, '이바다')
    time.sleep(0.4)
    pg.evaluate("() => { window.__listBad = true; }")
    pg.click('.vdh [data-act=voOk]')
    time.sleep(0.9)
    c = row_of(pg, '이바다')['st']
    pg.evaluate("() => { window.__listBad = false; }")
    check(tag, '목록을 못 받으면 하던 대로: 답이 나감 · 확인도 됨', a and b == 1 and c == 'ok', (a, b, c))
    # 1분 지나 창이 앞에 온 것처럼 = 새로 받기
    AGAIN = "() => { const g = Date.prototype.getTime; Date.prototype.getTime = function () { return g.call(this) + 61000; }; document.dispatchEvent(new Event('visibilitychange')); Date.prototype.getTime = g; }"
    # 마. 새로 받는 중: 목록은 바뀌었는데 화면은 아직 옛것
    start()
    pick(pg, '이바다')
    time.sleep(0.4)
    pg.evaluate("() => { const s = LecMock.staff, f = s.qna; s.qna = function () { const a = arguments; return new Promise(r => setTimeout(r, 2500)).then(() => f.apply(s, a)); }; }")
    fam('이바다', '화면에 아직 없는 글')
    calls('')
    pg.evaluate(AGAIN)
    time.sleep(0.6)
    c = calls('')
    a = pg.evaluate(texts)
    pg.click('.vdh [data-act=voOk]')
    b = wait_js(pg, "() => Array.prototype.some.call(document.querySelectorAll('.vdet .vbb'), function (x) { return x.textContent === '화면에 아직 없는 글'; })", timeout=1500)
    d = said(TOAST)
    time.sleep(0.3)
    c2 = calls('mark:ok')
    check(tag, '새로 받는 중(목록만 먼저 바뀌고 화면은 옛것) 확인했어요 → 하지 않고 새 글을 보여 줌', 'list' in c and '화면에 아직 없는 글' not in a and b and d and 'mark:ok' not in c2 and row_of(pg, '이바다')['st'] == 'sent', (c, a, b, d, c2, row_of(pg, '이바다')['st']))
    # 바. 새로 받기가 다른 자료 때문에 실패 → 화면은 옛것
    start()
    pick(pg, '이바다')
    time.sleep(0.4)
    pg.evaluate("() => { LecMock.staff.qna = () => Promise.reject(new Error('x')); }")
    fam('이바다', '받기가 깨진 사이의 글')
    calls('')
    pg.evaluate(AGAIN)
    time.sleep(0.9)
    c = calls('')
    a = pg.evaluate(texts)
    pg.fill('.vdet textarea', '옛 화면에서 쓴 답')
    pg.click('.vdet .vsend')
    b = wait_js(pg, "(t) => { var e = document.querySelector('.vfail'); return !!e && e.textContent.indexOf(t) === 0; }", HOLD)
    check(tag, '새로 받기가 깨져 화면이 옛것일 때 답 → «그사이 새 글이 와서 아직 보내지 않았어요» · 서버에 답 0', 'list' in c and '받기가 깨진 사이의 글' not in a and b and n_of('이바다', '옛 화면에서 쓴 답') == 0, (c, a, b, pg.evaluate(VO)[-300:]))
    # 사. 보내고 바로 다른 대화로
    start()
    pick(pg, '이바다')
    time.sleep(0.4)
    pg.evaluate("() => { window.__slow = { lec_voice_list: 700 }; }")
    fam('이바다', '다른 데 간 사이의 글')
    pg.fill('.vdet textarea', '보내고 나간 답')
    pg.click('.vdet .vsend')
    pick(pg, '김하늘')
    pg.fill('.vdet textarea', '하늘이에게 쓰는 중')
    a = said('이바다 대화의 답을 아직 보내지 않았어요 · 그사이 새 글이 왔어요')
    b = pg.input_value('.vdet textarea')
    pg.evaluate("() => { window.__slow = {}; }")
    pick(pg, '이바다')
    btn = pg.evaluate("() => Array.prototype.map.call(document.querySelectorAll('.vfail button'), function (b) { return b.textContent; })")
    n0 = n_of('이바다', '보내고 나간 답')
    check(tag, '답을 보내고 바로 다른 대화로 감 + 새 글 → 누구 답인지 알려 줌 · 쓰던 글은 그대로 · 돌아가면 «이대로 보내기»', a and b == '하늘이에게 쓰는 중' and btn == ['이대로 보내기', '고쳐 쓰기'] and n0 == 0, (a, b, btn, n0))
    pg.click('[data-act=voRetry]')
    ok = wait_js(pg, "() => !document.querySelector('.vfail') && !document.querySelector('.vm.r.pend')")
    check(tag, '돌아와 «이대로 보내기» → 서버에 한 줄', ok and n_of('이바다', '보내고 나간 답') == 1, ok)
    # 아. 목록 답이 아예 안 옴
    start()
    pick(pg, '이바다')
    time.sleep(0.4)
    pg.evaluate("() => { window.__slow = { lec_voice_list: 'hang' }; }")
    pg.fill('.vdet textarea', '목록이 멈춘 때의 답')
    pg.click('.vdet .vsend')
    time.sleep(5)
    a = n_of('이바다', '목록이 멈춘 때의 답')
    time.sleep(4.2)
    b = n_of('이바다', '목록이 멈춘 때의 답')
    pg.evaluate("() => { window.__slow = {}; }")
    check(tag, '목록 답이 아예 안 옴 → 5초에는 기다림 · 8초 뒤 답이 그대로 나감 · 못 보냄 표시 0', a == 0 and b == 1 and pg.locator('.vfail').count() == 0, (a, b, pg.evaluate(VO)[-300:]))
    # 자. 확인을 누르고 다른 대화에 갔다 온 뒤 처리가 실패
    start()
    pick(pg, '이바다')
    time.sleep(0.4)
    pg.evaluate("() => { window.__slow = { lec_voice_list: 1500, 'lec_voice_mark:ok': 'err' }; }")
    pg.click('.vdh [data-act=voOk]')
    pick(pg, '김하늘')
    pick(pg, '이바다')
    time.sleep(2.6)
    a = pg.evaluate("() => { var b = document.querySelector('.vdh [data-act=voOk]'); return b ? b.disabled : null; }")
    b = row_of(pg, '이바다')['st']
    pg.evaluate("() => { window.__slow = {}; }")
    if a is False:
        pg.click('.vdh [data-act=voOk]')
    ok = wait_js(pg, "() => !document.querySelector('.vdh [data-act=voOk]')")
    check(tag, '확인을 누르고 다녀온 뒤 처리가 실패 → 단추가 다시 눌림 · 누르면 확인됨', a is False and b == 'sent' and ok and row_of(pg, '이바다')['st'] == 'ok', (a, b, ok))
    check(tag, '자바스크립트 오류 0(그사이)', not errs, errs)


# ───────────────────────────────────────────── 히즈북스 «오늘» 알약(index.html · 가짜 supabase)

REF = 'vcfhttzbzgtszpuahibe'
NOW = datetime.datetime(2026, 12, 10, 15, 0, 0)


def b64u(o):
    return base64.urlsafe_b64encode(json.dumps(o).encode()).decode().rstrip('=')


def session(email, name):
    exp = int(time.time()) + 30 * 86400
    user = {'id': '00000000-0000-4000-8000-0000000000%02d' % (1 if email.startswith('benjamin') else 2), 'aud': 'authenticated', 'role': 'authenticated',
            'email': email, 'app_metadata': {'provider': 'email'}, 'user_metadata': {'name': name}, 'created_at': '2026-01-01T00:00:00Z'}
    tok = b64u({'alg': 'HS256', 'typ': 'JWT'}) + '.' + b64u({'sub': user['id'], 'email': email, 'role': 'authenticated', 'exp': exp, 'aud': 'authenticated'}) + '.c2ln'
    return {'access_token': tok, 'token_type': 'bearer', 'expires_in': 30 * 86400, 'expires_at': exp, 'refresh_token': 'r-fake', 'user': user}


class Fake:
    def __init__(self, voice, waiting=2):
        self.voice = voice      # None = 옛 서버(voice 칸 없음) · dict = {count, late}
        self.waiting = waiting
        self.todo = 0
        self.other = []

    def j(self, r, obj, status=200):
        return r.fulfill(status=status, content_type='application/json', headers={'access-control-allow-origin': '*'}, body=json.dumps(obj, ensure_ascii=False))

    def route(self, r):
        u = r.request.url
        if 'supabase.co' not in u:
            return r.continue_()
        if r.request.method == 'OPTIONS':
            return r.fulfill(status=204, headers={'access-control-allow-origin': '*', 'access-control-allow-headers': '*', 'access-control-allow-methods': '*'}, body='')
        p = u.split('?')[0]
        if p.endswith('/rpc/lec_todo'):
            self.todo += 1
            o = {'ok': True, 'waiting': {'count': self.waiting, 'items': []}, 'behind': [], 'left': [], 'locked': []}
            if self.voice is not None:
                o['voice'] = self.voice
            return self.j(r, o)
        if p.endswith('/rpc/lec_att_staff'):
            return self.j(r, {'ok': True, 'today': '2026-12-10', 'lectures': [], 'notstarted': [], 'band': {'n': 0, 'items': []}})
        if '/rest/v1/lec_lecture' in p:
            return self.j(r, [{'class_ids': ['C1'], 'lesson_on': '2026-12-09', 'lesson_more': [], 'hidden': False}])
        if '/auth/v1/' in p:
            return self.j(r, {})
        self.other.append((r.request.method, p.split('supabase.co')[-1]))
        if r.request.method == 'GET':
            return self.j(r, [])
        return self.j(r, [], 201)


DATA = {'classes': [{'id': 'C1', 'name': '가상 A반', 'owner': 'Joey', 'students': [{'id': 's1', 'name': '김가람', 'registeredAt': '2025.03.02'}]}],
        'records': [], 'exams': [], 'staff': {}, 'notices': {}}


def idx_page(br, port, fake, email='benjamin@his.kr', name='Benjamin', vw=1280, vh=900, clock=True):
    ctx = br.new_context(viewport={'width': vw, 'height': vh}, timezone_id='Asia/Seoul', locale='ko-KR')
    ctx.route('**/*', fake.route)
    ses = session(email, name)
    ctx.add_init_script("(function(){ try { if (!sessionStorage.getItem('__vc1t')) { sessionStorage.setItem('__vc1t','1'); localStorage.clear(); localStorage.setItem('sb-%s-auth-token', %s); localStorage.setItem('__his_remember','1'); localStorage.setItem('his-sys-v4', %s); localStorage.setItem('his-fix932','1'); } } catch(e){} })();"
                        % (REF, json.dumps(json.dumps(ses)), json.dumps(json.dumps(DATA, ensure_ascii=False), ensure_ascii=False)))
    pg = ctx.new_page()
    pg._errs = []
    pg.on('pageerror', lambda e: pg._errs.append(str(e)[:300]))
    if clock:
        pg.clock.install(time=NOW)
    pg.goto('http://127.0.0.1:%d/index.html' % port, wait_until='domcontentloaded', timeout=90000)
    return ctx, pg


PILL = """() => { var a = Array.prototype.filter.call(document.querySelectorAll('a.hc-vo'), function (x) { return x.getClientRects().length > 0; })[0]; if (!a) return null; var pv = a.querySelector('.hc-pv'), c = getComputedStyle(pv);
  return { t: a.innerText.replace(/\\s+/g, ' ').trim(), href: a.getAttribute('href'), late: a.getAttribute('data-hcls-late'), aria: a.getAttribute('aria-label'), rim: getComputedStyle(pv, '::after').borderImageSource.replace(/^.*lg\\/|\\?.*$|"?\\)$/g, ''), bd: getComputedStyle(a.querySelector('.hc-bd')).backgroundColor, col: c.color, h: Math.round(a.getBoundingClientRect().height) }; }"""


VIS = "() => Array.prototype.some.call(document.querySelectorAll('%s'), function (x) { return x.getClientRects().length > 0; })"
NVIS = "() => Array.prototype.filter.call(document.querySelectorAll('%s'), function (x) { return x.getClientRects().length > 0; }).length"


def pill_wait(pg, ms=40000):
    return wait_js(pg, VIS % 'a.hc-vo', timeout=ms)


def suite_idx(br, tag):
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(type('Q', (http.server.SimpleHTTPRequestHandler,), {'log_message': lambda *a: None}), directory=REPO))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    port = srv.server_address[1]
    try:
        # 원장님 · 늦은 글 있음
        f = Fake({'count': 3, 'late': 1})
        ctx, pg = idx_page(br, port, f)
        ok = pill_wait(pg)
        p = pg.evaluate(PILL) if ok else None
        check(tag, '원장님 «늦은 히즈톡 1» 알약', p and p['t'] == '늦은 히즈톡 1' and p['late'] == 'y', (p, f.other[:6], pg._errs[:3]))
        check(tag, '알약 주소 class-admin.html?w=t#voice', p and p['href'].endswith('class-admin.html?w=t#voice'), p)
        check(tag, '늦은 알약 = 글자와 숫자가 갈색(테는 3D 황동 그대로)', p and p['late'] == 'y' and p['col'] == p['bd'] == 'rgb(122, 88, 23)' and p['rim'] == 'hcV_2.webp', p)
        check(tag, '알약 aria «히즈톡 — 답을 기다리는 대화 3개, 그 가운데 늦은 것 1개»', p and '답을 기다리는 대화 3개' in p['aria'] and '늦은 것 1개' in p['aria'], p)
        both = pg.evaluate("() => [Array.prototype.filter.call(document.querySelectorAll('a.hc-pill'), function (x) { return x.getClientRects().length > 0; }).length, (document.body.innerText.match(/한마디/g) || []).length]")
        check(tag, '히즈클래스 알약 곁에 · «한마디» 글 없음', both[0] == 2 and both[1] == 0, both)
        n0 = f.todo
        print('    · 처음 lec_todo 부름 %d번' % n0, flush=True)
        # 10분마다(시계 흉내) · 그 전에는 안 부름
        pg.clock.run_for(5 * 60 * 1000)
        pg.wait_for_timeout(400)
        check(tag, '5분 뒤 = 다시 안 부름', f.todo == n0, (n0, f.todo))
        f.voice = {'count': 1, 'late': 0}
        pg.clock.run_for(5 * 60 * 1000 + 10 * 1000)  # 10분 틱 바로 뒤(10분 10초) — 아래 «1분 안» 시험이 60초 경계에 걸리지 않게
        ok = wait_js(pg, "() => Array.prototype.some.call(document.querySelectorAll('a.hc-vo'), function (a) { return a.getClientRects().length > 0 && a.innerText.replace(/\\s+/g, ' ').trim() === '히즈톡 1'; })", timeout=8000)
        check(tag, '10분 지나 = 한 번 다시 받아 «히즈톡 1»로 고침', ok and f.todo == n0 + 1, (n0, f.todo, pg.evaluate(PILL)))
        p = pg.evaluate(PILL)
        check(tag, '보통 알약 = 3D 황동 테 · 초록 글자와 숫자', p and p['late'] == 'n' and p['col'] == 'rgb(19, 68, 48)' and p['bd'] == 'rgb(12, 70, 49)' and p['rim'] == 'hcV_2.webp', p)
        shot(pg, 't_pill.png', '.home-main')
        # 창이 다시 앞에(1분 안 = 안 부름 · 1분 뒤 = 부름)
        n1 = f.todo
        pg.evaluate("() => window.dispatchEvent(new Event('focus'))")
        pg.wait_for_timeout(500)
        check(tag, '방금 받은 뒤 창이 앞에 와도 안 부름', f.todo == n1, (n1, f.todo))
        pg.clock.run_for(70 * 1000)
        pg.wait_for_timeout(300)
        n2 = f.todo
        f.voice = {'count': 0, 'late': 0}
        pg.evaluate("() => window.dispatchEvent(new Event('focus'))")
        ok = wait_js(pg, "() => !(" + (VIS % 'a.hc-vo') + ")()", timeout=8000)
        check(tag, '1분 넘어 창이 앞에 오면 다시 받음 · 0 이면 알약 없음', ok and f.todo == n2 + 1, (n2, f.todo))
        check(tag, '히즈클래스 알약은 그대로', pg.evaluate(NVIS % 'a.hc-pill') == 1)
        # 키오스크 중엔 다시 안 부름
        pg.evaluate("() => window.__L && window.__L.setState({ kiosk: true })") if pg.evaluate("() => !!window.__L") else None
        check(tag, '자바스크립트 오류 0(원장님)', not pg._errs, pg._errs)
        ctx.close()
        if SHOTS:  # 그림만 · 시계 흉내 없는 창에서(위 시계 시험을 건드리지 않게)
            f = Fake({'count': 3, 'late': 1})
            ctx, pg = idx_page(br, port, f, clock=False)
            pill_wait(pg)
            pg.wait_for_timeout(3000)
            shot(pg, 't_pill_late.png', '.home-main')
            ctx.close()
        # 원장님 · 99+
        f = Fake({'count': 120, 'late': 0})
        ctx, pg = idx_page(br, port, f, clock=False)
        p = pg.evaluate(PILL) if pill_wait(pg) else None
        check(tag, '120 → «히즈톡 99+»', p and p['t'] == '히즈톡 99+', p)
        ctx.close()
        # 옛 서버(voice 칸 없음)
        f = Fake(None)
        ctx, pg = idx_page(br, port, f, clock=False)
        wait_js(pg, VIS % 'a.hc-pill', timeout=40000)
        pg.wait_for_timeout(800)
        check(tag, '옛 서버 → 히즈톡 알약 없음 · 히즈클래스 알약 있음', pg.evaluate(NVIS % 'a.hc-vo') == 0 and pg.evaluate(NVIS % 'a.hc-pill') == 1, (f.todo, f.other[:5]))
        check(tag, '자바스크립트 오류 0(옛 서버)', not pg._errs, pg._errs)
        ctx.close()
        # 0 개
        f = Fake({'count': 0, 'late': 0})
        ctx, pg = idx_page(br, port, f, clock=False)
        wait_js(pg, VIS % 'a.hc-pill', timeout=40000)
        pg.wait_for_timeout(800)
        check(tag, '0 개 → 히즈톡 알약 없음', pg.evaluate(NVIS % 'a.hc-vo') == 0, f.todo)
        ctx.close()
        # 담당 선생님(Joey · 늦은 값이 와도 선생님은 안 셈 · 질문 0 이어도 맡은 반이 있으면 받음)
        f = Fake({'count': 2, 'late': 1}, waiting=0)
        ctx, pg = idx_page(br, port, f, email='joey@his.kr', name='Joey', clock=False)
        p = pg.evaluate(PILL) if pill_wait(pg) else None
        check(tag, '선생님 «히즈톡 2»(늦은 글 셈 안 함)', p and p['t'] == '히즈톡 2' and p['late'] == 'n', (p, f.todo, f.other[:5], pg._errs[:3]))
        if SHOTS:
            pg.wait_for_timeout(3000)
        shot(pg, 't_pill_teacher.png', '.home-main')
        check(tag, '자바스크립트 오류 0(선생님)', not pg._errs, pg._errs)
        ctx.close()
    finally:
        srv.shutdown()


def main():
    with Serve(), sync_playwright() as pw:
        if 'admin' in ONLY:
            br = pw.chromium.launch()
            pg = br.new_page(viewport={'width': 1280, 'height': 900})
            suite_admin(pg, 'c1280')
            br.close()
        if '그사이' in ONLY:
            br = pw.chromium.launch()
            pg = br.new_page(viewport={'width': 1280, 'height': 900})
            suite_between(pg, '그사이')
            br.close()
        if 'wk' in ONLY:
            br = pw.webkit.launch()
            pg = br.new_page(viewport={'width': 1280, 'height': 900})
            suite_admin(pg, 'wk1280')
            br.close()
        if 'idx' in ONLY:
            br = pw.chromium.launch()
            suite_idx(br, 'idx')
            br.close()
    bad = [r for r in RES if not r[0]]
    print('\n합계 %d · 통과 %d · 실패 %d' % (len(RES), len(RES) - len(bad), len(bad)))
    with open(out('vc1_t_e2e.log'), 'w', encoding='utf-8') as f:
        for r in RES:
            f.write(('ok  ' if r[0] else 'FAIL') + ' [%s] %s\n' % (r[1], r[2]))
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
