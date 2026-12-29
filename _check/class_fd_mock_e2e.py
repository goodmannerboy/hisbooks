# -*- coding: utf-8 -*-
# FD1 «보관함 폴더에 볼 사람» 연습 서버(class-mock.js) 규칙 시험 — 화면 없이 부름만(Playwright · Chromium)
# 실행: py -3 _check/class_fd_mock_e2e.py [옛 class-api.js · class-mock.js 가 든 폴더]   (옛 폴더를 주면 «연 폴더가 없으면 답이 옛것과 글자까지 같다»도 견줌)
import json, os, sys
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OLD = sys.argv[1] if len(sys.argv) > 1 else ''
RES = []
F1, F2 = '고1 11월 모의', '교과서 2과'
SV = '5e710000-0000-4000-8000-000000000001'
B = 'b0c00000-0000-4000-8000-00000000000'
HN, BD, PG, SB, JD, SE, YG = 's1001|김하늘', 's1002|이바다', 's1003|박구름', 's1004|최새봄', 's1005|정단비', 's1005|서은별', 's2002|윤가람'
NOW = 1798543200   # 2026-12-29 20:20(서울) · 초


def ck(name, ok, d=''):
    RES.append(bool(ok))
    if not ok:
        print('틀림', name, '::', str(d)[:900])


JS = r"""
  window.T = {
    s: function (fn, a) { return LecMock.staff.rpc(fn, a || {}).then(function (r) { return r && r.data || r; }, function (e) { return { http: e.status }; }); },
    v: function (sid, fn, a) { return T.s('lec_see', { p_sid: sid, p_fn: fn, p_args: a || {} }).then(function (r) { return r.ok ? r.r : r; }); }
  };
"""


def page(br, q='', root=HERE):
    c = br.new_context()
    c.clock.set_fixed_time(NOW)
    p = c.new_page()

    def serve(route):
        n = route.request.url.split('?')[0].rsplit('/', 1)[1]
        if n == 'p.html':
            return route.fulfill(content_type='text/html; charset=utf-8', body='<!DOCTYPE html><meta charset="utf-8"><script src="class-api.js"></script><script src="class-mock.js"></script><script>' + JS + '</script>')
        if n in ('class-api.js', 'class-mock.js'):
            return route.fulfill(content_type='text/javascript; charset=utf-8', path=os.path.join(root, n))
        return route.fulfill(status=404, body='')
    p.route('**/*', serve)
    p.goto('http://fd.test/p.html?demo=1' + q)
    p.evaluate("""(ids) => { var d = LecMock.db(); d.consent = d.consent.filter(function (c) { return ids.indexOf(c.sid) < 0; });
      ids.forEach(function (i) { d.consent.push({ sid: i, choice: 'agree', ver: LecMock.CONSENT_VER, at: '2026-12-01T10:00:00+00:00' }); }); LecMock.save(d); }""", [HN, BD, PG, SB, JD, SE, YG])
    return p


def ids(r):
    return [x['id'] for x in r['sets']]


def main():
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        p = page(br)
        s = lambda fn, a=None: p.evaluate('([f, a]) => T.s(f, a)', [fn, a or {}])
        v = lambda sid, fn='lec_set_home', a=None: p.evaluate('([i, f, a]) => T.v(i, f, a)', [sid, fn, a or {}])
        sets = lambda: p.evaluate('() => LecMock.db().set')
        # 0) 처음 = 연 폴더 없음 · 답이 옛것과 같음
        a0 = v(HN)
        ck('처음 · 볼 사람 표가 비어 있음', s('lec_box_list')['folds'] == [], s('lec_box_list').get('folds'))
        ck('처음 · 학생 목록에 fo 없음', a0['ok'] and all('fo' not in x for x in a0['sets']), a0)
        if OLD:
            o = page(br, root=OLD)
            for sid in (HN, BD, SB, YG, JD):
                for fn, a in (('lec_set_home', {}), ('lec_set_more', {'p_from': 0}), ('lec_set_more', {'p_from': 40}), ('lec_set_home_v2', {})):
                    x, y = o.evaluate('([i, f, a]) => T.v(i, f, a)', [sid, fn, a]), v(sid, fn, a)
                    ck('옛 답과 같음 · %s %s' % (sid[:5], fn), x == y, (x, y))
            x, y = o.evaluate("() => T.s('lec_set_list_staff')"), s('lec_set_list_staff')
            for it in y['items']:
                for k in ('fold', 'sids', 'box', 'fd', 'fi'):
                    it.pop(k, None)
            ck('옛 답과 같음 · 선생님 목록', x == y)
            x, y = o.evaluate("() => T.s('lec_box_list')"), s('lec_box_list')
            y.pop('folds')
            ck('옛 답과 같음 · 보관함', x == y)
            n = page(br, '&nofold=1')
            for fn, a in (('lec_set_list_staff', {}), ('lec_box_list', {}), ('lec_set_get', {'p_set': SV}), ('lec_set_staff', {'p_set': SV})):
                x, y = o.evaluate('([f, a]) => T.s(f, a)', [fn, a]), n.evaluate('([f, a]) => T.s(f, a)', [fn, a])
                ck('nofold=1 답이 옛것과 같음 · ' + fn, x == y)
            ck('nofold=1 · 새 함수 404', n.evaluate("() => T.s('lec_fold_put', { p_folder: 'x', p_d: {} })") == {'http': 404} and n.evaluate("() => T.s('lec_set_board', { p_cls: 'c-g1a' })") == {'http': 404})
        hand0 = [x for x in sets() if x['id'] == SV][0]
        # 1) 틀린 부름
        put = lambda f, d: s('lec_fold_put', {'p_folder': f, 'p_d': d})
        for f, d, e in ((F1, {'new': True}, 'dup'), ('없는 폴더', {'cls': []}, 'none'), ('', {}, 'folder'), (F1, {'name': F2}, 'dup'), (F1, {'name': ' '}, 'folder'), (F1, {'cls': ['*']}, 'cls'), (F1, {'cls': 'c'}, 'cls'),
                        (F1, {'cls': ['c%d' % i for i in range(31)]}, 'cls'), (F1, {'sids': [1]}, 'sid'), (F1, {'opt': {'tn': 0}}, 'input'), (F1, {'opt': {'pc': 69}}, 'input'), (F1, {'opt': {'at': 4}}, 'input'), (F1, {'opt': {'rx': ['x']}}, 'input')):
            r = put(f, d)
            ck('틀린 부름 %s %s' % (f, json.dumps(d, ensure_ascii=False)[:40]), r == {'ok': False, 'err': e}, r)
        ck('틀린 부름 뒤 그대로', s('lec_box_list')['folds'] == [] and len(sets()) == len([x for x in sets() if not x.get('box_id')]))
        # 2) 반 열기: 세트마다 한 번 · 손으로 올린 것도 한 장
        r = put(F1, {'cls': ['c-g1a']})
        ck('반 열기', r['ok'] and r['made'] == 3 and r['open'] == 3 and r['cls'] == ['c-g1a'] and r['sids'] == [], r)
        h = v(HN)
        by = {x['title']: x for x in h['sets'] if x.get('fo') == F1}
        ck('학생 목록 = 폴더 세트 한 번씩', len([x for x in h['sets'] if x.get('fo') == F1]) == 3 and [by[t]['fi'] for t in ('고1 11월 모의 18~24번', '고1 11월 모의 29~35번', '고1 11월 모의 36~40번')] == [1, 2, 3], by)
        ck('손으로 올린 것이 남음(공부한 적 없음)', by['고1 11월 모의 18~24번']['id'] == SV, by)
        ck('다시 불러도 그대로(약속 1)', put(F1, {'cls': ['c-g1a']})['made'] == 0 and ids(v(HN)) == ids(h))
        ck('손 세트는 그대로(약속 3)', [x for x in sets() if x['id'] == SV][0] == hand0)
        ck('다른 반 학생에게는 안 보임(약속 5)', all('fo' not in x for x in v(YG)['sets']) and v(YG)['sets'] == [])
        bl = s('lec_box_list')
        ck('보관함 목록', bl['folds'] == [{'f': F1, 'cls': ['c-g1a'], 'sids': [], 'opt': {}}] and [len(x['up']) for x in bl['items']] == [2, 1, 1, 0, 0, 0] and bl['items'][1]['up'][0]['fold'] is True, bl['folds'])
        # 3) 반 표: 손 세트 줄과 폴더 세트 줄이 같은 결과(x)
        L = {x['title']: x for x in sets() if x.get('box_id')}
        bd = s('lec_set_board', {'p_cls': 'c-g1a'})
        rows = {x['id']: x['c'] for x in bd['sets']}
        l1 = L['고1 11월 모의 18~24번']['id']
        ck('반 표 · 이바다 어휘 칸', rows[SV].get(BD) == {'t': 'fail', 'b': 83, 'n': 2, 's': 42}, rows[SV].get(BD))
        ck('반 표 · 쌍둥이 칸은 x 를 더 줌', rows[l1].get(BD) == {'t': 'fail', 'b': 83, 'n': 2, 's': 42, 'x': SV} and HN not in rows[l1], rows[l1])
        gu = [x for x in sets() if x['kind'] == 'gu' and 'c-g1a' in x['class_ids']][0]
        rec = [x for x in p.evaluate('() => LecMock.db().srec') if x['set_id'] == gu['id'] and x['sid'] == BD and x['st'] in ('done', 'gone') and (':' in x['k']) == bool(gu.get('rx'))]
        m = len(gu.get('rx') or [1]) * (gu['rec_n'] or len(gu['items']))   # 녹음할 문장 = 고른 수만큼(열쇠 섞기로 정해짐)
        last = {}
        for x in sorted(rec, key=lambda x: x.get('done_at') or ''):
            last[x['k']] = x
        ck('반 표 · 구문 칸', rows[gu['id']][BD] == {'d': len(last), 'k': sum(x['mark'] == 'ok' for x in last.values()), 'a': sum(x['mark'] == 'again' for x in last.values()), 'm': m,
                                             'y': sum(not x['mark'] and x['st'] == 'done' for x in last.values())}, (rows[gu['id']][BD], len(last), m, [(x['k'], x['st'], x['mark'], x.get('done_at')) for x in last.values()]))
        ck('반 표 · 틀린 부름', s('lec_set_board', {'p_cls': ''}) == {'ok': False, 'err': 'cls'} and s('lec_set_board', {'p_cls': '*'}) == {'ok': False, 'err': 'cls'})
        # 4) 시험을 보고 → 닫고 → 다시 열기(약속 2)
        l2 = L['고1 11월 모의 29~35번']['id']
        p.evaluate("""([id, sid]) => { var d = LecMock.db(); d.sprog.push({ sid: sid, set_id: id, cards: { k1: { s: 1 } }, kn: ['k1'], tn: 1, f1: 10, last_sc: 1, best: 10, pass_at: null, sv_day: null, sv_n: 0,
          first_at: '2026-12-29T10:00:00+00:00', last_at: '2026-12-29T10:00:00+00:00' }); LecMock.save(d); }""", [l2, HN])
        n0 = len(p.evaluate('() => LecMock.db().sprog'))
        r = put(F1, {'cls': []})
        ck('반 닫기', r['ok'] and r['cls'] == [] and r['open'] == 1, r)
        ck('닫으면 안 보임 · 손 세트는 그대로', ids(v(HN)) == ids(a0) and all('fo' not in x for x in v(HN)['sets']))
        ck('닫아도 기록은 그대로', len(p.evaluate('() => LecMock.db().sprog')) == n0 and len([x for x in sets() if x.get('box_id')]) == 3)
        ck('닫은 폴더의 세트는 목록의 up 에서 빠짐', [len(x['up']) for x in s('lec_box_list')['items']] == [1, 0, 0, 0, 0, 0])
        put(F1, {'cls': ['c-g1a']})
        me = [x for x in v(HN)['sets'] if x['id'] == l2]
        ck('다시 켜면 기록 그대로 이어짐(약속 2)', me and me[0]['me']['tn'] == 1 and me[0]['me']['best'] == 10, me)
        # 5) 고른 학생: 같은 번호 다른 이름
        r = put(F2, {'sids': [JD, '없는|학생', JD]})
        ck('고른 학생', r['ok'] and r['sids'] == [JD] and r['made'] == 3, r)
        ck('고른 학생에게만', len([x for x in v(JD)['sets'] if x.get('fo') == F2]) == 3 and v(SE)['sets'] == [] and not [x for x in v(HN)['sets'] if x.get('fo') == F2])
        ck('반 표에 고른 학생의 세트', len([x for x in s('lec_set_board', {'p_cls': 'c-g1a'})['sets']]) == 3 + 3 + 3 and s('lec_set_board', {'p_cls': 'c-g2b'})['sets'] == [])
        # 5-1) 고른 학생의 이름을 학원 명단에서 고침 · 그만둠
        def nm(sid, to):
            p.evaluate("""([i, t]) => { var d = LecMock.db(); d.classes.forEach(function (c) { (c.students || []).forEach(function (x) { if (x.id + '|' + x.name === i) { if (t) x.name = t; else x.withdrawn = true; } }); }); LecMock.save(d); }""", [sid, to])
        of = lambda: [x['sids'] for x in s('lec_box_list')['folds'] if x['f'] == F2][0]
        put(F2, {'sids': [SB, PG, JD]})
        nm(SB, '최봄'); nm(PG, '박가람'); nm(JD, '정아람')
        ck('이름만 고침 · 아무것도 안 누름 = 적힌 그대로', of() == [SB, PG, JD], of())
        r = put(F2, {'cls': ['c-g2b']})
        ck('반만 바꾸면 학생 목록은 그대로', r['ok'] and r['sids'] == [SB, PG, JD], r)
        r = put(F2, {'cls': [], 'sids': [SB, PG, JD, BD, '없는|학생']})
        ck('들어온 적 있는 학생 = 새 이름 · 없는 학생과 번호가 겹치는 학생 = 적힌 그대로 · 모르는 학생 = 뺌', r['ok'] and r['sids'] == ['s1004|최봄', PG, JD, BD], r)
        ck('폴더 세트의 볼 사람도 새 이름', [x['sids'] for x in sets() if x.get('fold') and x['title'].startswith('2과')] == [of()] * 3, [(x['title'], x.get('sids')) for x in sets() if x.get('box_id')])
        p.evaluate("() => { var d = LecMock.db(); d.consent.push({ sid: 's1004|최봄', choice: 'agree', ver: LecMock.CONSENT_VER, at: '2026-12-01T10:00:00+00:00' }); LecMock.save(d); }")
        ck('새 이름의 학생에게 보임', len([x for x in v('s1004|최봄').get('sets') or [] if x.get('fo') == F2]) == 3, v('s1004|최봄'))
        r = put(F2, {'sids': [SB, 's1004|최봄', PG]})
        ck('옛 이름과 새 이름이 함께 와도 한 번', r['sids'] == ['s1004|최봄', PG], r)
        r = put(F2, {'sids': ['s1004|최봄']}); r = put(F2, {'sids': ['s1004|최봄', PG]})
        ck('한 번 뺀 옛 이름은 다시 못 넣음', r['sids'] == ['s1004|최봄'], r)
        nm('s1004|최봄', None); put(F2, {'sids': ['s1004|최봄', BD]})
        ck('그만둔 학생도 적힌 동안은 남음', of() == ['s1004|최봄', BD], of())
        s('lec_forget', {'p_skey': BD})
        ck('명단에 있는 학생은 기록을 지워도 볼 수 있음', of() == ['s1004|최봄', BD], of())
        s('lec_forget', {'p_skey': 's1004|최봄'})
        ck('명단에 없는 학생의 기록을 지우면 볼 사람 이름도 지움', of() == [BD] and all('s1004|최봄' not in (x.get('sids') or []) for x in sets()), of())
        nm('s1003|박가람', '박구름'); nm('s1005|정아람', '정단비')
        put(F2, {'sids': [JD]})
        ck('되돌림', of() == [JD] and len([x for x in v(JD)['sets'] if x.get('fo') == F2]) == 3)
        # 5-2) 이름을 고친 학생이 앱을 먼저 연 뒤, 옛 이름을 든 선생님 화면이 다른 칩을 누름
        put(F2, {'sids': [BD, JD]})
        k = p.evaluate("() => LecMock.rpc('lec_login', { p_name: '이바다', p_pin: '2345', p_dev: 't' }).key"); nm(BD, '이바람'); BN = 's1002|이바람'
        h = p.evaluate("k => LecMock.rpc('lec_home', { p_key: k })", k)
        ck('학생이 앱을 열면 폴더에도 새 이름', h['ok'] and of() == [BN, JD], [h.get('ok'), h.get('err'), of()])
        r = put(F2, {'sids': [BD, JD, HN]})
        ck('옛 이름으로 와도 이미 있던 그 학생은 그대로', r['sids'] == [BN, JD, HN] and [x['sids'] for x in sets() if x.get('fold') and x['title'].startswith('2과')] == [[BN, JD, HN]] * 3, r)
        r = put(F2, {'sids': [BD, BN, JD]}); ck('옛 이름과 새 이름이 함께 와도 한 번(앱을 연 뒤)', r['sids'] == [BN, JD], r)
        r = put(F2, {'sids': [JD]}); r = put(F2, {'sids': [BD, JD]})
        ck('폴더에 없는 학생은 옛 이름으로 들어오지 못함', r['sids'] == [JD], r)
        nm(BN, '이바다'); h = p.evaluate("k => LecMock.rpc('lec_home', { p_key: k })", k); nm(JD, '정아람'); put(F2, {'sids': ['s1005|정아람']})
        r = put(F2, {'sids': [JD, HN]})
        ck('번호를 두 학생이 쓰면 옛 이름으로 짐작하지 않음', h['ok'] and r['sids'] == [HN], [h.get('ok'), r])
        nm('s1005|정아람', '정단비'); put(F2, {'sids': [JD]})
        ck('다시 되돌림', of() == [JD], of())
        # 6) 시험 방식
        r = put(F1, {'opt': {'tn': 5, 'pc': 80, 'at': 2, 'rx': ['vo', 'ih'], 'vn': 3}})
        q = {x['title']: x for x in sets() if x.get('box_id') and x['title'].startswith('고1')}
        ck('시험 방식 적용', r['opt'] == {'tn': 5, 'pc': 80, 'at': 2, 'rx': ['ih', 'vo'], 'vn': 3} and all((x['test_n'], x['pass_pc'], x['ans_t'], x['rx'], x['rec_n']) == (5, 80, 2, ['vo'], 3) for x in q.values()), q)
        one = q['고1 11월 모의 29~35번']['id']
        s('lec_set_testn', {'p_set': one, 'p_n': 3})
        ck('한 세트만 따로 바꿈', [x['test_n'] for x in sets() if x['id'] == one] == [3])
        r = put(F1, {'opt': {'tn': 5, 'pc': 80, 'at': 2, 'rx': ['vo', 'ih'], 'vn': 3}})
        ck('같은 값을 다시 적용해도 모두 같게', r['ok'] and [x['test_n'] for x in sets() if x['id'] == one] == [5], [x['test_n'] for x in sets() if x['id'] == one])
        r = put(F1, {'opt': {'tn': 299}})
        ck('문항이 더 적은 세트에도 폴더 값 그대로 적음 · 학생에게는 전부', r['ok'] and [x['test_n'] for x in sets() if x['id'] == one] == [299] and [x.get('test_n') for x in v(HN)['sets'] if x['id'] == one] == [None], ([x['test_n'] for x in sets() if x['id'] == one], [x.get('test_n') for x in v(HN)['sets'] if x['id'] == one]))
        r = put(F1, {'opt': {}})
        q = {x['title']: x for x in sets() if x.get('box_id') and x['title'].startswith('고1')}
        ck('시험 방식 비움', r['opt'] == {} and all((x['test_n'], x['pass_pc'], x['rx'], x['rec_n']) == (None, None, None, None) for x in q.values()), q)
        # 7) 넣기 · 고치기 · 옮기기 · 이름 바꾸기
        r = s('lec_box_put', {'p_folder': F1, 'p_sets': [{'title': '고1 11월 모의 41~45번', 'items': [{'n': '1', 'w': 'river', 'm': '강'}, {'n': '2', 'w': 'cloud', 'm': '구름'}]}]})
        ck('폴더에 넣으면 저절로 나옴', r['ok'] and [x['fi'] for x in v(HN)['sets'] if x['title'] == '고1 11월 모의 41~45번'] == [4], r)
        b4 = r['res'][0]['id']
        l4 = [x for x in sets() if x.get('box_id') == b4][0]
        r = s('lec_set_put', {'p_id': l4['id'], 'p_kind': 'voc', 'p_title': '새 이름', 'p_cls': ['아무 반'], 'p_on': '2030-01-01', 'p_items': [{'k': 'k1', 'n': '1', 'w': 'river', 'm': '강물'}, {'n': '2', 'w': 'stone', 'm': '돌'}], 'p_pick': None})
        l4b = [x for x in sets() if x.get('box_id') == b4][0]
        g = s('lec_box_get', {'p_id': b4})['set']
        ck('폴더 세트를 고치면 보관함도 같게', r['ok'] and r['id'] == l4['id'] and l4b['title'] == '새 이름' and l4b['class_ids'] == ['c-g1a'] and l4b['posted_on'] == l4['posted_on'] and g['title'] == '새 이름' and [x['m'] for x in g['items']] == ['강물', '돌'], (r, g))
        ck('바뀐 문항은 새 열쇠 · 남은 문항은 옛 열쇠', [x['k'] for x in l4b['items']] == ['k1', 'k3'], l4b['items'])
        ck('폴더 안 같은 이름은 안 됨', s('lec_set_put', {'p_id': l4['id'], 'p_kind': 'voc', 'p_title': '고1 11월 모의 29~35번', 'p_cls': [], 'p_on': None, 'p_items': [{'w': 'a', 'm': '가'}], 'p_pick': None}).get('err') == 'dup')
        ck('폴더 세트는 바로 못 지움', s('lec_set_del', {'p_set': l4['id']}) == {'ok': False, 'err': 'fold'})
        r = s('lec_box_move', {'p_ids': [b4], 'p_folder': F2})
        l4c = [x for x in sets() if x.get('box_id') == b4][0]
        ck('다른 폴더로 옮기면 그 폴더의 볼 사람', r['ok'] and l4c['class_ids'] == [] and l4c['sids'] == [JD] and l4c['id'] == l4['id'], l4c)
        r = put(F1, {'name': '고1 11월 모의고사'})
        ck('폴더 이름 바꾸기', r['ok'] and r['folder'] == '고1 11월 모의고사' and [x['f'] for x in s('lec_box_list')['folds']] == ['고1 11월 모의고사', F2] and v(HN)['sets'][0].get('fo') == '고1 11월 모의고사', r)
        bx = [x['id'] for x in s('lec_box_list')['items'] if x['folder'] == '고1 11월 모의고사']
        r = s('lec_box_move', {'p_ids': bx, 'p_folder': F1})
        ck('세트를 모두 새 이름으로 = 볼 사람도 함께', r['ok'] and [(x['f'], x['cls']) for x in s('lec_box_list')['folds']] == [(F1, ['c-g1a']), (F2, [])], s('lec_box_list')['folds'])
        # 8) 지우기
        r = s('lec_box_del', {'p_ids': [B + '2', B + '3']})
        k = [x for x in sets() if x['id'] == l2]
        ck('기록이 있는 폴더 세트는 숨긴 세트로', r == {'ok': True, 'n': 2, 'kept': 1} and k and k[0]['hidden'] and k[0]['box_id'] is None and not [x for x in sets() if x['title'] == '고1 11월 모의 36~40번'], r)
        ck('숨긴 것은 학생에게 안 보임', l2 not in ids(v(HN)))
        r = s('lec_fold_del', {'p_folder': F2})
        ck('폴더 지우기', r == {'ok': True, 'n': 4, 'kept': 0} and not [x for x in v(JD)['sets'] if x.get('fo') == F2] and s('lec_fold_del', {'p_folder': F2}) == {'ok': False, 'err': 'none'}, r)
        r = put('빈 폴더', {'new': True, 'cls': ['c-g1a']})
        ck('빈 폴더 만들기', r['ok'] and r['open'] == 0 and r['made'] == 0 and '빈 폴더' in [x['f'] for x in s('lec_box_list')['folds']], r)
        ck('손 세트는 끝까지 그대로(약속 3)', [x for x in sets() if x['id'] == SV][0] == hand0)
        # 9) 연습 자료
        q = page(br, '&fold=1')
        z = q.evaluate("() => T.s('lec_set_board', { p_cls: 'c-g1a' })")
        y = q.evaluate("() => T.v('%s', 'lec_set_home')" % YG)
        ck('?fold=1 자료', q.evaluate('() => LecMock.foldRows()')[0]['sids'] == [YG] and len(y['sets']) == 3 and sum(len(x['c']) for x in z['sets']) >= 9, (y, z))
        br.close()
    print('맞음 %d / %d' % (sum(RES), len(RES)))
    sys.exit(0 if all(RES) else 1)


main()
