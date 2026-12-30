# -*- coding: utf-8 -*-
# OM1 «OMR 채점» 연습 서버(class-mock.js + class-mock-omr.js) 규칙 시험 — 화면 없이 부름만(Playwright · Chromium)
# 실행: py -3 _check/class_omr_mock.py [옛 class-api.js · class-mock.js 가 든 폴더]   (옛 폴더를 주면 «?omr=1 이 없으면 답이 옛것과 글자까지 같다»도 견줌)
import hashlib, json, os, re, sys
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OLD = sys.argv[1] if len(sys.argv) > 1 else ''
RES = []
HN, BD, PG, SB, JD = 's1001|김하늘', 's1002|이바다', 's1003|박구름', 's1004|최새봄', 's1005|정단비'
GW, GR, SE, GN = 's2001|한겨울', 's2002|윤가람', 's1005|서은별', 's2003|강노을'
G1 = (HN, BD, PG, SB, JD)
LG = dict([('L%02d' % i, 'l') for i in range(1, 18)] + [(y, g) for g, a in (('c', '01 03 05 06 07 18 19'), ('i', '02 04 13 14 22 24'), ('f', '15 16 17 21'), ('g', '11 12 20'), ('d', '08 09 10 23')) for y in ['R' + x for x in a.split()]])   # 유형 → 묶음
GEU = ('R03', 'R04', 'R05', 'R06', 'R07', 'R13', 'R14', 'R18', 'R19')   # 근거를 쓰는 아홉 유형
NOW = 1798543200   # 2026-12-29 20:20(서울) · 초


def ck(name, ok, d=''):
    RES.append(bool(ok))
    if not ok:
        print('틀림', name, '::', str(d)[:600])


JS = r"""
  window.T = {
    s: function (fn, a) { return LecMock.staff.rpc(fn, a || {}).then(function (r) { return r; }, function (e) { return { http: e.status }; }); },
    k: {},
    /* 학생 열쇠를 저장소에 바로 넣음(로그인 화면을 거치지 않고) */
    key: function (sid, cls) {
      if (T.k[sid]) return T.k[sid];
      var d = LecMock.db(), at = new Date().toISOString();
      T.k[sid] = 'tk-' + sid;
      d.key.push({ key: T.k[sid], sid: sid, rid: sid.split('|')[0], pin: '', sname: sid.split('|')[1], cls: [cls], sch: '', dev: 't', created_at: at, last_at: at });
      LecMock.save(d);
      return T.k[sid];
    }
  };
"""


def page(br, q='&omr=1', root=HERE):
    c = br.new_context()
    c.clock.set_fixed_time(NOW)
    p = c.new_page()
    p.bad, p.got = [], []
    p.on('pageerror', lambda e: p.bad.append(str(e)))

    def serve(route):
        n = route.request.url.split('?')[0].rsplit('/', 1)[1]
        p.got.append(n)
        if n == 'p.html':
            return route.fulfill(content_type='text/html; charset=utf-8', body='<!DOCTYPE html><html><head><meta charset="utf-8"></head><body><script src="class-omr-d.js"></script><script src="class-api.js"></script><script src="class-mock.js"></script><script>' + JS + '</script></body></html>')
        if n in ('class-api.js', 'class-mock.js', 'class-mock-omr.js', 'class-omr-d.js') and os.path.exists(os.path.join(root, n)):
            return route.fulfill(content_type='text/javascript; charset=utf-8', path=os.path.join(root, n))
        return route.fulfill(status=404, body='')
    p.route('**/*', serve)
    p.goto('http://om.test/p.html?demo=1' + q)
    p.evaluate("""([ids, g1]) => { var d = LecMock.db(); d.consent = d.consent.filter(function (c) { return ids.indexOf(c.sid) < 0; });
      ids.forEach(function (i) { d.consent.push({ sid: i, choice: 'agree', ver: LecMock.CONSENT_VER, at: '2026-12-01T10:00:00+00:00' }); }); LecMock.save(d);
      ids.forEach(function (i) { T.key(i, g1.indexOf(i) >= 0 ? 'c-g1a' : 'c-g2b'); }); }""", [[HN, BD, PG, SB, JD, GW, GR, SE, GN], G1])
    return p


# 서버(SQL OM1)가 실제로 낸 답의 칸 이름과 꼴 — 글은 옮기지 않고 꼴만. n 수 · b 참거짓 · s 글 · z null · x 아무것(뒤에 z = null 도 됨) · [꼴] 묶음(None 은 «[꼴, 'z']»처럼 z 를 더함) · {'*': 꼴} 번호 이름 · 'C-' 카드(e f 없음) 'C' 카드 'H' 채점 전 확인 시험 카드
ME3 = {'s': 'n', 'used': 'n', 'run': 'b'}
RESF = {'ok': 'n', 'n': 'n', 'pt': 'nz', 'gr': 'nz', 'lok': 'nz', 'lpt': 'nz', 'used': 'n', 'late': 'b', 'bad': ['n'], 'left': ['n']}
CHKF = {'on': 's', 'n': 'n', 's': 'n', 'ok': 'nz', 'ready': 'b'}
FXF = {'p': 'n', 'a': ['n'], 'r': 'n', 'e': 'nz', 'v': (['n'], 'z'), 'k?': 'n', 'g?': 's', 'l?': ['s'], 'w?': ['n'], 'm?': 'n', 'c?': 's'}   # 이름 끝의 ? = 없어도 되는 칸 · l 눌러 본 어휘 w 어휘 둘 m 문장 뜻 c 막힌 곳
FXN = {'p': 'n', 'e': 'nz', 'nx': 'n', 'k?': 'n', 'l': ['s'], 'w?': ['n'], 'm?': 'n'}   # 물을 것이 남음 = 정답 a · 맞음 r · 근거 g · 막힌 곳 c 가 없음
WYN = 'v1 v2 v3 v4 s s1 s2 s3 s4 l1 l2 l3 o o1 o2 o3 o4 t t1 t2 m m1 m2 m3'.split()
OPENF = {'ok': 'b', 'now': 'n', 'id': 's', 'title': 's', 'kd': 's', 'src': 's', 'nos': ['n'], 'ty': ['s'], 'sk': ['n'], 'n': 'n', 'no': 's', 'mins': 'nz', 'lim': 'nz', 'due': 'sz', 'late': 'b', 'full': 'b',
         'aud': ({'id': 's', 'n': 'n', 'dur': 'n', 'at': ['n'], 'q': 'x'}, 'z'), 'me': dict(ME3, clk='b', pz='n', fa='nz', la='nz', pick=['n'], flag=['n'], at=['n'], lp=['n']), 'res': 'z', 'q': {}, 'fx': {}, 'chk': 'z'}
DONEF = dict(OPENF, aud=(dict(OPENF['aud'][0], x='x'), 'z'), res=RESF, q={'*': 'C'}, fx={'*': FXF}, chk=(CHKF, 'z'))
AUTOF = {'ok': 'b', 'now': 'n', 'me': ME3}
FIXF = dict(AUTOF, res=RESF, fx={'*': FXF}, q={'*': 'E'}, x={'*': 'x'}, chk=(CHKF, 'z'))
NXF = dict(FIXF, fx={'*': FXN}, q={}, x={})
MOREF = {'omr': [{'id': 's', 'title': 's', 'kd': 's', 'n': 'n', 'no': 's', 'mins': 'nz', 'on': 's', 'due': 'sz', 's': 'n', 'p': 'n', 'ok': 'nz', 'left': 'nz'}], 'chk': [{'id': 's', 'title': 's', 'n': 'n', 'on': 's', 's': 'n'}]}
CHKO = {'ok': 'b', 'now': 'n', 'id': 's', 'title': 's', 'on': 's', 'ready': 'b', 'n': 'n', 'it': [{'ty': 's', 'src': 's', 'f': 'n', 'q': 'H'}], 'vo': [['x']], 'me': {'s': 'n', 'pick': ['n'], 'vp': ['n'], 'la': 'nz'}, 'res': 'z', 'a': 'z', 'ex': 'z', 'va': 'z'}
CHKD = dict(CHKO, res={'ok': 'n', 'n': 'n', 'vok': 'n', 'vn': 'n'}, a=[['n']], ex=[{'?': 'k w kw e f b1 cl cw'}], va=['n'])
SHI = {'ty': 's', 'src': 's', 'no': 'n', 'f': 'n', 'a': ['n'], 'q': 'C'}
SHE = {'sid': 's', 'name': 's', 'cls': 's', 'it': [SHI], 'rest': ['n'], 'vo': [['s']]}
SHAPE = {
    'lec_more · 시작 전': MOREF, 'lec_more · 확인 시험이 열린 뒤': MOREF, 'lec_omr_open · 시작 전': OPENF, 'lec_omr_open · 푸는 중': OPENF,
    'lec_omr_save · 시작': AUTOF, 'lec_omr_save · 답 저장': AUTOF, 'lec_omr_save · 멈춤': AUTOF, 'lec_omr_save · 이어 감': AUTOF, 'lec_omr_save · 채점': dict(DONEF, q={'*': 'C-'}, fx={}),
    'lec_omr_save · 다시 고르기': FIXF, 'lec_omr_save · 다시 고르기 · 어법': FIXF, 'lec_omr_save · 어법 두 걸음': FIXF, 'lec_omr_open · 다시 고르는 중': DONEF, 'lec_omr_save · 새 차례 · 다시 고르기': NXF, 'lec_omr_save · 새 차례 · 어휘 둘과 문장 뜻': NXF, 'lec_omr_open · 새 차례 도중': dict(DONEF, fx={'*': FXN}, q={'*': 'C-'}), 'lec_omr_save · 새 차례 · 근거': FIXF, 'lec_omr_open · 다 함': DONEF,
    'lec_omr_chk_open · 이레 전': dict(CHKO, it=[], vo=[]), 'lec_omr_chk_open · 시작 전': CHKO, 'lec_omr_chk_save · 자동 저장': {'ok': 'b', 'now': 'n'}, 'lec_omr_chk_save · 내기': CHKD,
    'lec_omr_box': {'ok': 'b', 'rows': [{'id': 's', 'kd': 's', 'rk': 'sz', 'g': 'sz', 'y': 'nz', 'm': 'nz', 'title': 's', 'n': 'n', 'no1': 'n', 'mins': 'nz', 'q': 'n', 'qn': ['n'], 'au': 'b', 'by': 's', 'mine': 'b'}]},
    'lec_omr_key_get': {'ok': 'b', 'id': 's', 'kd': 's', 'title': 's', 'g': 'sz', 'no1': 'n', 'n': 'n', 'ans': ['s'], 'ty': ['s'], 'p3': ['n'], 'mins': 'nz', 'used': 'n', 'mine': 'b'},
    'lec_omr_key_put · 문제집 새로': {'ok': 'b', 'id': 's'}, 'lec_omr_put · 새로 · 전체 70분': {'ok': 'b', 'id': 's'}, 'lec_omr_put · 문제집': {'ok': 'b', 'id': 's'},
    'lec_omr_list': {'ok': 'b', 'today': 's', 'rows': [{'id': 's', 'key': 's', 'title': 's', 'kd': 's', 'n': 'n', 'no': 's', 'nos': ['n'], 'mins': 'nz', 'cls': ['s'], 'on': 's', 'due': 'sz', 'hidden': 'b', 't': 'n', 'd': 'n', 'all': 'n', 'by': 's', 'mine': 'b'}]},
    'lec_omr_staff': {'ok': 'b', 'today': 's', 'id': 's', 'key': 's', 'title': 's', 'kd': 's', 'src': 's', 'nos': ['n'], 'no': 's', 'ty': ['s'], 'sk': ['n'], 'ans': ['s'], 'mins': 'nz', 'due': 'sz', 'on': 's', 'cls': ['s'], 'hidden': 'b', 'by': 's', 'mine': 'b', 'cards': {'*': 'C'}, 'wr': {'*': [['x']]}, 'dist': {'*': ['n']},
                      'rows': [{'sid': 's', 'name': 's', 'cls': 's', 'cid': ['s'], 's': 'n', 'clk': 'b', 'used': 'n', 'pz': 'n', 'late': 'bz', 'at': 'sz', 'ok': 'nz', 'n': 'n', 'p': 'n', 'lok': 'nz', 'lpt': 'nz', 'pt': 'nz', 'gr': 'nz', 'bad': ['n'], 'left': ['n'],
                                'wy': ({'*': 's'}, 'z'), 'chk': (dict(CHKF, pr='b'), 'z')}]},
    'lec_omr_new': {'ok': 'b', 'g': 's', 'st': [{'sid': 's', 'name': 's', 'cls': 's', 'it': [SHI], 'n': 'n'}]}, 'lec_omr_vset': {'ok': 'b', 'id': 's', 'n': 'n', 'title': 's'},
    'lec_omr_stu': {'ok': 'b', 'name': 's', 'cls': 's', 'n': 'n', 'it': 'n', 'wk': 'sz', 'ex': {'l?': 'n', 'c?': 'n', 'i?': 'n', 'f?': 'n', 'g?': 'n', 'd?': 'n'}, 'vo': [['s']], 'vs': 'b', 'nw': ({'g': 's', 'n': 'n'}, 'z'), 'g': [{'g': 's', 'n': 'n', 'w': 'n'}], 'ty': [{'ty': 's', 'n': 'n', 'w': 'n', 'c': {y + '?': 'n' for y in WYN}}], 'list': [{'id': 's', 'title': 's', 'ok': 'n', 'n': 'n', 'used': 'n', 'at': 's', 'w': 'n', 'wy': {'*': 's'}, 'kn': ['n'], 'm': 'nz', 'f': 'b'}]},
    'lec_omr_sheet · 오답 시험지': {'ok': 'b', 'title': 's', 'kind': 's', 'items': [SHE]}, 'lec_omr_sheet · 확인 시험지': {'ok': 'b', 'title': 's', 'kind': 's', 'items': [dict(SHE, vs=[['x']], va=['n'])]},
    'lec_omr_redo': {'ok': 'b'}, 'lec_omr_key_del': {'ok': 'b'}, 'lec_omr_del': {'ok': 'b'},
    '오류': {'ok': 'b', 'err': 's'}, '오류 input': {'ok': 'b', 'err': 's', 'f': 's'},
}


def fit(sp, v, w=''):
    """꼴이 다른 자리의 목록(빈 목록 = 같음)"""
    if isinstance(sp, tuple):
        return [] if v is None else fit(sp[0], v, w)
    if sp in ('C', 'C-', 'H', 'E'):
        no = {'C': (), 'C-': ('e', 'f', 'ol'), 'H': ('e', 'f', 'k', 'w', 'kw', 'b1', 'cl', 'cw', 'r', 'v', 'gl', 'kn', 'kv', 'km', 'ol', 'fs'), 'E': ()}[sp]
        if not isinstance(v, dict):
            return ['%s 카드 아님' % w]
        ok = not set(v) & set(no) and (set(v) <= {'e', 'f', 'ol'} and 'e' in v if sp == 'E' else {'st', 's', 'o'} <= set(v))
        return [] if ok else ['%s 카드 칸 %s' % (w, sorted(v))]
    if isinstance(sp, str):
        k = 'z' if v is None else 'b' if isinstance(v, bool) else 'n' if isinstance(v, int) else 's' if isinstance(v, str) else '묶음'
        return [] if 'x' in sp or k in sp else ['%s = %s(%s 여야)' % (w, k, sp)]
    if isinstance(sp, list):
        if not isinstance(v, list):
            return ['%s 묶음 아님' % w]
        return ['%s 빈 묶음 아님' % w] if v and not sp else sum((fit(sp[0], x, w + '[]') for x in v), [])[:3]
    if not isinstance(v, dict):
        return ['%s 이름 묶음 아님' % w]
    if '*' in sp:
        return ([] if all(re.fullmatch(r'\d+', k) for k in v) else ['%s 번호 이름 아님' % w]) + sum((fit(sp['*'], x, w + '.*') for x in v.values()), [])[:3]
    if '?' in sp:
        return [] if set(v) <= set(sp['?'].split()) else ['%s 모르는 칸 %s' % (w, sorted(v))]
    sp = {k.rstrip('?'): x for k, x in sp.items() if not k.endswith('?') or k[:-1] in v}
    return (['%s 칸: 없음 %s · 더 있음 %s' % (w, sorted(set(sp) - set(v)), sorted(set(v) - set(sp)))] if set(sp) != set(v) else []) + sum((fit(sp[k], v[k], w + '.' + k) for k in sp if k in v), [])


def words(t):
    return re.findall(r"[A-Za-z']+", t)


def card(w, ty, a, c):
    """설계서 3절 꼴"""
    s = c['s']
    has = lambda t, x: 0 <= x[0] < x[1] <= len(t) and (x[0] == 0 or not t[x[0] - 1].isalnum()) and (x[1] == len(t) or not t[x[1]].isalnum()) and t[x[0]:x[1]].strip() == t[x[0]:x[1]]
    ck(w + '문장 수', 5 <= len(s) <= 10, len(s))
    ck(w + '글자 줄 = 문장 수', len(c['r']) == len(s) and all(x in 'QNTBGCPYDESF' for x in c['r']), (len(s), c['r']))
    ck(w + '지시문', c['st'].endswith('?'))
    ck(w + '정답 범위', a in (1, 2, 3, 4, 5), a)
    ck(w + '보기', c['o'] == [] if ty in ('R11', 'R12', 'R15', 'R17', 'R20') else len(c['o']) == 5 == len(set(c['o'])), c['o'])
    ck(w + '어휘 셋(어법에는 w · v 없음)', 'v' not in c and 'w' not in c if ty == 'R11' else len(c['v']) == 3 and all(len(v) == 4 == len(set(v)) and all(len(x) <= 12 and not re.search('[,/()~]', x) for x in v[1:]) for v in c['v']), c.get('v'))
    txt = (' '.join(s) + ' ' + ' '.join(c.get('gv', []))).lower()
    for v in c.get('v', []):
        ck(w + '어휘가 지문에 있음 · ' + v[0], re.search(r'(?<![a-z])' + re.escape(v[0].lower()) + r'(?![a-z])', txt), v)
    ck(w + '한 줄 설명', c.get('w', '요.').endswith('요.') and c['e'].endswith('요.') and len(c.get('w', '')) <= 50 and len(c['e']) <= 75, (len(c.get('w', '')), len(c['e'])))
    ck(w + '글 규칙', not re.search('!|~|단어|완벽|점수', c.get('w', '') + c['e'] + c['st']) and not re.search('정답|[①②③④⑤]', c.get('w', '')))
    if ty in ('R11', 'R16', 'R17'):
        ck(w + 'k 없음', 'k' not in c)
    else:
        ck(w + '근거', 1 <= len(c['k']) <= 3 and len(set(c['k'])) == len(c['k']) and all(0 <= k < len(s) for k in c['k']), c.get('k'))
    if ty in GEU:   # k = [으뜸, 강한 다른 문장(글 차례), 약한 문장(글 차례)] · kw = 강한 다른 문장의 보기 답
        q, ks = c.get('kw', []), c['k'][1:]
        ck(w + 'kw 와 k 의 차례', len(q) <= len(ks) and ks[:len(q)] == sorted(ks[:len(q)]) and ks[len(q):] == sorted(ks[len(q):]) and ('kw' not in c or q), (c['k'], q))
        ck(w + 'kw 글', all(x.endswith('요.') and len(x) <= 50 and x != c['w'] and not re.search('!|~|단어|완벽|점수|정답|[①②③④⑤]', x) for x in q), q)
        ck(w + '설명에 든 영어는 그 문장에 있음', all(e.strip().lower() in s[k].lower() for k, x in zip(c['k'], [c['w']] + q) for e in re.findall(r"[A-Za-z][A-Za-z' ]*[A-Za-z]", x)), (c['k'], c['w'], q))
    else:
        ck(w + 'kw 없음', 'kw' not in c)
    if ty in ('R11', 'R12', 'R20'):
        ck(w + '밑줄 다섯', len(c['m']) == 5 and all(has(s[x[0]], x[1:]) for x in c['m']) and c['m'] == sorted(c['m']), c['m'])
        x = c['m'][a - 1]
        t = s[x[0]][x[1]:x[2]]
        ck(w + '해설이 그 밑줄', t in c['e'], (t, c['e']))
    if ty == 'R11':
        f = c['f']
        ck(w + '고치기', len(f['x']) == 2 == len(f['y']) and len({t, f['r'], *f['x']}) == 4 and len({f['p'], *f['y']}) == 3 and f['r'] in c['e'], f)
    else:
        ck(w + 'f 없음', 'f' not in c)
    if ty == 'R04':
        u = c['ul']
        ck(w + '밑줄', has(s[u[0]], u[1:]) and u[0] not in c['k'] and s[u[0]][u[1]:u[2]] in c['st'], u)
    if ty in ('R13', 'R14'):
        ck(w + '빈칸', s[c['b']].count('____') == 1 == ' '.join(s).count('____') and c['b'] not in c['k'], c.get('b'))
    else:
        ck(w + '빈칸 없음', '____' not in ' '.join(s))
    if ty == 'R15':
        ck(w + '번호 다섯', len(c['n5']) == 5 and c['n5'] == sorted(set(c['n5'])) and c['n5'][a - 1] not in c['k'], c['n5'])
    if ty == 'R16':
        b = c['blk']
        ck(w + '단락', sorted(b) == ['A', 'B', 'C'] and sorted(n for k in b for n in range(b[k][0], b[k][1] + 1)) == list(range(len(s))), b)
        n = [len(words(' '.join(s[b[k][0]:b[k][1] + 1]))) for k in 'ABC']
        gv = len(words(' '.join(c['gv']))) / (sum(n) / 3)
        ck(w + '단락 길이 1.6 이하', max(n) / min(n) <= 1.6, n)
        ck(w + '주어진 글 ÷ 단락 평균', .37 <= gv <= 1.35, (gv, n))
        ck(w + 'cl', c['b1'] in c['cl'] and all(has(s[b[k][0]], c['cl'][k]) for k in c['cl']), c['cl'])
        ck(w + 'b1 = 정답의 첫 단락', c['o'][a - 1][1] == c['b1'], c['b1'])
    if ty == 'R17':
        ck(w + '자리 다섯', len(c['pos']) == 5 and c['pos'] == sorted(set(c['pos'])) and c['pos'][0] >= -1 and c['pos'][-1] < len(s), c['pos'])
        ck(w + 'cw', c['cw'] and all(has(' '.join(c['gv']), x) for x in c['cw']), c['cw'])
    if ty == 'R18':
        ck(w + '요약', '____(A)' in c['sum'] and '____(B)' in c['sum'] and all(x.count(' …… ') == 1 for x in c['o']), c['sum'])


def main():
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        p = page(br)
        I = p.evaluate('() => LecMock.omr.ids')
        O1, O2, O3, O4, O5, O6 = [I['O%d' % i] for i in range(1, 7)]

        def st(sid, fn, **a):
            return p.evaluate("([s, f, a]) => { a.p_key = T.key(s); try { return LecMock.rpc(f, a); } catch (e) { return { http: e.status || String(e) }; } }", [sid, fn, a])

        def s(fn, a=None):
            return p.evaluate('([f, a]) => T.s(f, a)', [fn, a or {}])

        def er(r):
            return r.get('err') if r.get('ok') is False else r
        op = lambda sid, i: st(sid, 'lec_omr_open', p_id=i)
        sv = lambda sid, i, d: st(sid, 'lec_omr_save', p_id=i, p_d=d)
        co = lambda sid, i: st(sid, 'lec_omr_chk_open', p_id=i)
        cs = lambda sid, i, d: st(sid, 'lec_omr_chk_save', p_id=i, p_d=d)
        me = lambda n, ad=False: p.evaluate('([n, a]) => LecMock.staff.setMe({ name: n, admin: a })', [n, ad])
        tick = lambda sec: p.context.clock.set_fixed_time(sec)
        KS = p.evaluate('() => LecMock.omr.keys')
        QS = p.evaluate('() => LecMock.omr.Q')
        A1 = {n + 1: int(x) for n, x in enumerate(KS[0]['ans'])}   # 과제 ①(2026-10)의 정답
        wrong = lambda n: A1[n] % 5 + 1
        md = lambda x: hashlib.md5(x.encode()).hexdigest()
        ck('md5', p.evaluate("(a) => a.map(LecMock.omr.md5)", ['', 'abc', HN + 'g1_2023_0933', '가' * 40]) == [md(x) for x in ('', 'abc', HN + 'g1_2023_0933', '가' * 40)])

        # ---------------------------------------------------------------- 지문 카드
        seen, cnt = {}, {}
        for k in KS:
            for no, c in (QS[k['rk']] if k['kd'] == 'mock' else {}).items():
                w = '%s-%s %s ' % (k['rk'], no, c['ty'])
                ck(w + '유형 · 정답 = 정답 묶음', c['ty'] == k['ty'][int(no) - 1] and k['ans'][int(no) - 1] == str(c['a']), c['a'])
                j = json.dumps(c['j'], sort_keys=True)
                if j in seen:
                    continue
                seen[j] = 1
                cnt[c['ty']] = cnt.get(c['ty'], 0) + 1
                card(w, c['ty'], c['a'], c['j'])
                h = p.evaluate("([j, ty]) => { try { j.ty = ty; var b = document.createElement('div'); b.innerHTML = LecOmrD.pass(j, {}); return b.textContent; } catch (e) { return 'ERR ' + e; } }", [c['j'], c['ty']])
                miss = [x for t in c['j']['s'] for x in words(t.replace('____', ' ')) if x not in h]
                ck(w + 'LecOmrD.pass 로 그려짐', not h.startswith('ERR') and not miss, (h[:200], miss[:3]))
        NQ = p.evaluate('() => LecMock.omr.NQ')
        nq = [(k, no, c) for k, x in NQ.items() for no, c in x['cs'].items()]
        for k, no, c in nq:
            card('새 지문 %s-%s ' % (k, no), c['ty'], c['a'], c['j'])
            h = p.evaluate("([j, ty]) => { try { j.ty = ty; var b = document.createElement('div'); b.innerHTML = LecOmrD.pass(j, {}); return b.textContent; } catch (e) { return 'ERR ' + e; } }", [c['j'], c['ty']])
            ck('새 지문 %s-%s 그려짐' % (k, no), not h.startswith('ERR') and all(x in h for y in c['j']['s'] for x in words(y.replace('____', ' '))), h[:200])
        ck('새 지문 열 문항 = R04 넷 · R13 셋 · R14 셋 · 정답 자리가 고름 · 같은 글 없음', sorted(c['ty'] for _, _, c in nq) == ['R04'] * 4 + ['R13'] * 3 + ['R14'] * 3 and all(sum(c['a'] == i for _, _, c in nq) == 2 for i in range(1, 6))
           and len({c['j']['s'][0] for _, _, c in nq} | {json.loads(j)['s'][0] for j in seen}) == 10 + len({json.loads(j)['s'][0] for j in seen}) and not set(NQ) & set(QS), [(c['ty'], c['a']) for _, _, c in nq])
        ck('열여덟 유형에 둘씩', len(cnt) == 18 and set(cnt.values()) == {2}, cnt)
        kn = [(c['ty'], len(c['j']['k']), len(c['j'].get('kw', []))) for c in QS['g1_2025_09'].values() if c['ty'] in GEU]
        ck('요지 문장이 여럿 · 보기 답 없는 약한 문장 · 셋까지', any(b == 2 for _, a, b in kn) and any(a > 1 + b for _, a, b in kn) and sum(b > 0 for _, a, b in kn) >= 7, kn)

        # ---------------------------------------------------------------- 첫 화면
        r = st(HN, 'lec_more')
        o = {x['id']: x for x in r['omr']}
        ck('목록 다섯(고2 반 것은 없음)', set(o) == {O1, O2, O3, O4, O5}, list(o))
        ck('목록 칸', all(set(x) == {'id', 'title', 'kd', 'n', 'no', 'mins', 'on', 'due', 's', 'p', 'ok', 'left'} for x in r['omr']))
        ck('상태 0 · 1 · 2 · 3 · 3', [o[i]['s'] for i in (O1, O2, O3, O4, O5)] == [0, 1, 2, 3, 3], [(o[i]['s'], o[i]['left']) for i in (O1, O2, O3, O4, O5)])
        ck('번호 글', (o[O1]['no'], o[O2]['no'], o[O2]['n'], o[O2]['p']) == ('1~45', '18~45', 28, 7), o[O2])
        ck('문제집 = 빼는 문항 둘', (o[O4]['kd'], o[O4]['n'], o[O4]['mins'], o[O4]['left']) == ('book', 18, None, 0), o[O4])
        ck('전체 채점', (o[O3]['ok'], o[O3]['left']) == (35, 8), o[O3])
        ck('확인 시험 한 줄(날짜가 온 것만)', [(x['id'], x['s'], x['on'], x['n']) for x in r['chk']] == [(O5, 0, '2026-12-28', 8)], r['chk'])

        # ---------------------------------------------------------------- 열기
        r = op(HN, O1)
        ck('여는 칸', set(r) == {'ok', 'now', 'id', 'title', 'kd', 'src', 'nos', 'ty', 'sk', 'n', 'no', 'mins', 'lim', 'due', 'late', 'full', 'aud', 'me', 'res', 'q', 'fx', 'chk'}, sorted(r))
        ck('시작 전', r['now'] == NOW and r['me'] == {'s': 0, 'clk': False, 'used': 0, 'run': False, 'pz': 0, 'fa': None, 'la': None, 'pick': [0] * 45, 'flag': [0] * 45, 'at': [-1] * 45, 'lp': [-1] * 45} and r['res'] is None and r['q'] == {} and r['fx'] == {} and r['chk'] is None, r['me'])
        ck('회차 글 · 소리', r['src'] == '2026년 10월 고1' and r['full'] is True and r['lim'] == 4200 and r['aud']['id'] == 'a11d0000-0100-4000-8000-000000000001' and len(r['aud']['at']) == 17, r['aud'])
        ck('독해만 = 소리 없음', op(HN, O2)['aud'] is None and op(HN, O2)['full'] is False)
        ck('정답이 안 보임', '"ans"' not in json.dumps(r) and '"a"' not in json.dumps(r))
        ck('틀린 열쇠', all(p.evaluate("([f, a]) => { a.p_key = 'zz'; return LecMock.rpc(f, a); }", [f, a]) == {'ok': False, 'err': 'key'} for f, a in (('lec_omr_open', {'p_id': O1}), ('lec_omr_save', {'p_id': O1, 'p_d': {}}), ('lec_omr_chk_open', {'p_id': O5}), ('lec_omr_chk_save', {'p_id': O5, 'p_d': {}}))))
        ck('남의 반 · 없는 것', [er(x) for x in (op(HN, O6), sv(HN, O6, {'start': 1}), op(GN, O1), co(GN, O5), cs(GN, O5, {}), op(HN, I['K1']))] == ['none'] * 6)
        ck('동의 전', p.evaluate("([i, s]) => { var d = LecMock.db(), c = d.consent, r; d.consent = c.filter(function (x) { return x.sid !== s; }); LecMock.save(d); r = LecMock.rpc('lec_omr_open', { p_key: T.key(s), p_id: i }); d = LecMock.db(); d.consent = c; LecMock.save(d); return r; }", [O1, JD]) == {'ok': False, 'err': 'consent'})
        ck('칸이 빠진 부름 = 404', p.evaluate("() => { try { LecMock.rpc('lec_omr_open', { p_key: 'a' }); return 0; } catch (e) { return e.status; } }") == 404)

        # ---------------------------------------------------------------- 시계 · 저장(정단비)
        ck('시작 전 빈 저장 = 줄을 안 만듦', sv(JD, O1, {}) == {'ok': True, 'now': NOW, 'me': {'s': 0, 'used': 0, 'run': False}} and op(JD, O1)['me']['s'] == 0)
        ck('시작 전 채점 = start · 묶음이 아니면 input', er(sv(JD, O1, {'end': 1})) == 'start' and er(sv(JD, O1, [1])) == 'input' == er(cs(HN, O5, [1])))
        r = sv(JD, O1, {'start': 1, 'clk': 1})
        ck('시작', r == {'ok': True, 'now': NOW, 'me': {'s': 1, 'used': 0, 'run': True}}, r)
        tick(NOW + 100)
        r = sv(JD, O1, {'pick': {'1': 3, '2': 4, '99': 1, '3': 9, 'x': 1}, 'flag': {'2': 1}, 'at': {'1': 40, '2': 90}, 'used': 100, 'run': 1})
        ck('저장 · 시각으로 셈', r['me'] == {'s': 1, 'used': 100, 'run': True}, r)
        r = op(JD, O1)
        ck('모르는 번호 · 범위 밖 값은 버림', r['me']['pick'][:4] == [3, 4, 0, 0] and r['me']['flag'][1] == 1 and r['me']['at'][:3] == [40, 90, -1], r['me'])
        tick(NOW + 160)
        ck('화면을 닫아도 흐름', op(JD, O1)['me']['used'] == 160)
        r = sv(JD, O1, {'run': 0, 'pz': 1})
        ck('멈춤', r['me'] == {'s': 1, 'used': 160, 'run': False}, r)
        tick(NOW + 400)
        r = sv(JD, O1, {})
        ck('멈춘 동안 안 흐름 · 빈 저장', r == {'ok': True, 'now': NOW + 400, 'me': {'s': 1, 'used': 160, 'run': False}}, r)
        sv(JD, O1, {'run': 1, 'pz': 1})
        sv(JD, O1, {'pz': 1})
        ck('run 0 = 멈춤 하나 더(pz 를 안 보내도) · 같은 값을 보내면 그대로', op(JD, O1)['me']['pz'] == 1)
        tick(NOW + 420)
        r = sv(JD, O1, {'used': 5})
        ck('줄지 않음', r['me']['used'] == 180, r)
        ck('두 번 보내도 멈춤 1', op(JD, O1)['me']['pz'] == 1)
        ck('시작을 또 보내도 그대로', sv(JD, O1, {'start': 1, 'clk': 0})['me'] == {'s': 1, 'used': 180, 'run': True})
        sv(JD, O1, {'pick': {'2': 0}, 'fix': {'1': {'p': 3}}})
        r = op(JD, O1)
        ck('비우기 · 채점 전 다시 고르기는 안 들어감', r['me']['pick'][1] == 0 and r['fx'] == {}, r['fx'])
        # 끊긴 채 멈춤 · 이어서 · 이 풀이의 번호표(fa) · 마지막 저장(la) — 서버(om1_chain c)와 같은 경우
        ck('시작 없이 온 답 = 줄을 안 만듦', sv(SB, O1, {'pick': {'1': 3}, 'flag': {'2': 1}}) == {'ok': True, 'now': NOW + 420, 'me': {'s': 0, 'used': 0, 'run': False}} and [op(SB, O1)['me'][k] for k in ('s', 'fa', 'la')] == [0, None, None])
        sv(SB, O1, {'start': 1, 'clk': 1, 'pick': {'1': 3}}); r = op(SB, O1)['me']; ck('시작 = 시작한 때와 마지막 저장 · 함께 온 답', (r['fa'], r['la'], r['pick'][0], r['run']) == (NOW + 420, NOW + 420, 3, True), r)
        tick(NOW + 1320); r = sv(SB, O1, {}); ck('빈 저장 = 흐른 그대로 · 마지막 저장은 안 바뀜', r['me']['used'] == 900 and op(SB, O1)['me']['la'] == NOW + 420, r)
        r = sv(SB, O1, {'run': 0, 'pz': 1, 'used': 300}); ck('끊긴 채 멈춘 시간은 뺌', r['me'] == {'s': 1, 'used': 300, 'run': False} and op(SB, O1)['me']['pz'] == 1 and op(SB, O1)['me']['la'] == NOW + 1320, r)
        r = sv(SB, O1, {'run': 0, 'pz': 1, 'used': 300}); ck('두 번 보내도 그대로', r['me']['used'] == 300 and op(SB, O1)['me']['pz'] == 1, r); r = sv(SB, O1, {'run': 0, 'used': 100}); ck('멈춘 뒤 줄여 보낸 것은 안 받음', r['me']['used'] == 300, r)
        sv(SB, O1, {'run': 1}); tick(NOW + 2320); r = sv(SB, O1, {'run': 1, 'pz': 2, 'used': 420}); ck('끊긴 채 멈췄다 이어 감 = 학생이 푼 만큼', r['me'] == {'s': 1, 'used': 420, 'run': True}, r); r = sv(SB, O1, {'run': 1, 'used': 5}); ck('적어 둔 것 아래로는 안 줄어듦', r['me']['used'] == 420, r)
        p.evaluate("([i, s]) => { var d = LecMock.db(); delete d.om.tr[i + '|' + s]; LecMock.save(d); }", [O1, SB]); r = sv(SB, O1, {'pick': {'2': 4}, 'at': {'2': 9}}); ck('선생님이 다시 풀게 한 뒤 앞 화면에서 온 답 = 줄 없음 · 채점은 start', r['me']['s'] == 0 and op(SB, O1)['me']['fa'] is None and er(sv(SB, O1, {'pick': {'2': 4}, 'end': 1})) == 'start', r); tick(NOW + 420)
        # 채점: 18 · 31 · 44 를 틀리고 2 를 비움 · 43 · 45 는 제한 시간 뒤에 고침
        pk = {str(n): A1[n] for n in A1}
        pk.update({'2': 0, '18': wrong(18), '31': wrong(31), '44': wrong(44)})
        at = {str(n): 60 * n for n in A1}
        at.update({'45': 4300, '43': 4290})
        tick(NOW + 5000)
        r = sv(JD, O1, {'pick': pk, 'at': at, 'lp': {'45': 0, '43': A1[43]}, 'end': 1})
        ck('채점 = 여는 답 전체', r['me']['s'] == 2 and r['me']['used'] == 4760 and r['me']['run'] is False and r['res']['bad'] == [2, 18, 31, 44] == r['res']['left'], r.get('res'))
        ck('맞힌 수 · 제한 시간 안의 수', (r['res']['ok'], r['res']['n'], r['res']['lok'], r['res']['used']) == (41, 45, 40, 4760), r['res'])
        ck('배점 · 등급', r['res']['pt'] == 100 - sum(3 if n in KS[0]['p3'] else 2 for n in (2, 18, 31, 44)) and r['res']['lpt'] == r['res']['pt'] - 2 and r['res']['gr'] == 1 and len(KS[0]['p3']) == 10, r['res'])
        ck('카드 = 틀린 것만 · 해설 없음', sorted(r['q']) == ['18', '31'] and all('e' not in c and 'f' not in c and 'k' in c for c in r['q'].values()), list(r['q']))
        ck('확인 시험은 이레 뒤', r['chk'] == {'on': '2027-01-05', 'n': 2, 's': 0, 'ok': None, 'ready': False}, r['chk'])
        ck('목록에 아직 안 보임', st(JD, 'lec_more')['chk'] == [])
        tick(NOW + 6000)
        r2 = sv(JD, O1, {'pick': {'2': 1}, 'end': 1, 'used': 9000, 'pz': 5})
        ck('채점 뒤 바꾸기 · 두 번 채점 = 그대로', (r2['res'], r2['me'], r2['chk']) == (r['res'], r['me'], r['chk']), r2['me'])
        r = sv(JD, O1, {'fix': {'18': {'p': A1[18], 'e': 0, 'v': [1, 0, 1]}, '1': {'p': 1}, '31': {'p': 9}}})
        ck('다시 고르기', r['fx'] == {'18': {'p': A1[18], 'a': [A1[18]], 'r': 1, 'e': 0, 'v': [1, 0, 1], 'c': 'l1'}} and list(r['q']) == ['18'] and sorted(r['q']['18']) == ['e', 'ol'] and r['res']['left'] == [2, 31, 44] and r['me'] == {'s': 2, 'used': 4760, 'run': False} and r['x'] == {} and set(r) == {'ok', 'now', 'me', 'res', 'fx', 'q', 'x', 'chk'}, r)
        r = sv(JD, O1, {'fix': {'18': {'p': 5, 'e': 1, 'v': [1, 1, 1]}}})
        ck('다시 고르기는 처음 한 번', r['fx']['18']['p'] == A1[18] and r['fx']['18']['e'] == 0, r['fx'])
        r = op(JD, O1)
        ck('해설은 다시 고른 카드에만', 'e' in r['q']['18'] and 'e' not in r['q']['31'] and list(r['fx']) == ['18'], r['fx'])
        r = sv(JD, O1, {'fix': {'2': {'p': 1, 'e': 1, 'v': [1, 1, 1]}, '31': {'p': 0, 'e': 1, 'v': 'x'}, '44': {'p': 2, 'e': None, 'v': None}}})
        ck('걸음은 온 그대로 · 틀린 꼴은 null · 듣기 번호면 해설 그림의 크기', (r['fx']['2']['e'], r['fx']['2']['v'], r['fx']['31']['v'], r['fx']['31']['e'], r['fx']['31']['r']) == (1, [1, 1, 1], None, 1, 0) and list(r['x']) == ['2'] and len(r['x']['2']) >= 2, (r['fx'], r['x']))
        ck('다 하면 s 3', r['me']['s'] == 3 and r['res']['left'] == [] and st(JD, 'lec_more')['omr'][0]['s'] == 3, r['res'])
        tick(NOW)

        # ---------------------------------------------------------------- 오답(김하늘 ③) · 문제집
        r = op(HN, O3)
        ck('오답 남음', (r['me']['s'], r['res']['ok'], r['res']['lok'], r['me']['pz'], len(r['res']['bad'])) == (2, 35, 31, 1, 10), r['res'])
        ck('비운 것 · 시간 뒤의 것', [r['me']['pick'][n - 1] for n in (8, 31)] == [0, 0] and all(r['me']['at'][n - 1] > 4200 for n in (34, 43, 44, 45)), r['me']['at'])
        ck('정답 · 해설은 다시 고른 것만', 'e' in r['q']['21'] and not {'e', 'f'} & set(r['q']['29']) and sorted(r['fx']) == ['21', '8'], list(r['fx']))
        ck('stp 는 다시 고르기 뒤에만', sv(HN, O3, {'stp': {'29': {'v': [1, 1]}}})['fx'] == {})
        r = sv(HN, O3, {'fix': {'29': {'p': 4}}})
        ck('어법 다시 고르기 = f 가 옴', r['fx']['29'] == {'p': 4, 'a': [4], 'r': 1, 'e': None, 'v': None} and set(r['q']['29']) == {'e', 'f'}, r['fx'])
        b4 = op(HN, O3)['fx']['21']
        r = sv(HN, O3, {'stp': {'29': {'v': [1, 0]}, '21': {'v': [1, 1], 'w': [1, 1], 'm': 2, 'g': '바꾼 글'}}})
        ck('어법의 v 는 어법에만 · 끝난 문항은 stp 로 안 바뀜', r['fx']['29']['v'] == [1, 0] and r['fx']['21'] == b4 == op(HN, O3)['fx']['21'], r['fx'])
        ck('stp 도 처음 한 번', sv(HN, O3, {'stp': {'29': {'v': [1, 1]}}})['fx']['29']['v'] == [1, 0])
        r = op(HN, O4)
        ck('문제집: 답 둘 · 모두 맞음 · 주관식', r['sk'] == [19, 20] and r['src'] == '' and r['res']['ok'] == 15 and r['res']['pt'] is None and r['fx']['9']['a'] == [3] and r['q'] == {} and r['lim'] is None and r['chk'] is None, r['res'])
        r = sv(PG, O4, {'start': 1, 'pick': {'3': 4}, 'end': 1})
        ck('답 둘 가운데 하나면 맞음 · «모두 맞음»은 비워도', 3 not in r['res']['bad'] and 7 not in r['res']['bad'] and r['res']['ok'] == 2 and r['me']['clk'] is False and r['me']['used'] == 0, r['res'])

        # ---------------------------------------------------------------- 확인 시험
        r = co(HN, O3)
        ck('이레 전 = 안 열림', r['ok'] and r['ready'] is False and r['it'] == [] and r['vo'] == [] and r['n'] == 9, r)
        ck('이레 전 저장 = early', er(cs(HN, O3, {'pick': {'0': 1}})) == 'early')
        ck('확인 시험이 없는 과제 = none', er(co(HN, O1)) == 'none' == er(co(HN, O4)))
        r = co(HN, O5)
        ck('여는 칸(확인 시험)', set(r) == {'ok', 'now', 'id', 'title', 'on', 'ready', 'n', 'it', 'vo', 'me', 'res', 'a', 'ex', 'va'} and all(set(x) == {'ty', 'src', 'f', 'q'} for x in r['it']), sorted(r))
        ck('확인 시험 열림', r['ready'] and r['n'] == 8 == len(r['it']) and r['me'] == {'s': 0, 'pick': [0] * 8, 'vp': [0] * len(r['vo']), 'la': None} and [r[k] for k in ('res', 'a', 'ex', 'va')] == [None] * 4, r['me'])
        ck('같은 유형 · 아직 안 나간 회차', [x['f'] for x in r['it']] == [18, 19, 22, 23, 26, 30, 41, 42] and all(re.match(r'202[23]년 9월 고1 %d번$' % x['f'], x['src']) for x in r['it']), [(x['src'], x['f']) for x in r['it']])
        ck('채점 전 가림', all(not set(x['q']) & {'e', 'f', 'k', 'w', 'kw', 'b1', 'cl', 'cw', 'r', 'v', 'gl', 'kn', 'kv', 'km', 'ol', 'fs'} for x in r['it']), [sorted(x['q']) for x in r['it']][:2])
        ex = []
        z = op(HN, O5)
        rk = p.evaluate('(i) => { const d = LecMock.db(), o = d.om.omr.find(x => x.id === i); return d.om.key.find(k => k.id === o.key).rk; }', O5)
        for n, y in sorted(z['fx'].items(), key=lambda q: int(q[0])):   # 손셈: 뜻을 틀렸거나 눌러 본 어휘 가운데 틀린 뜻 둘이 있는 것(옛 꼴 v · 새 꼴 w · 눌러 본 l) · 어법은 빼고
            j = QS[rk].get(n, {}).get('j', {})
            if z['ty'][z['nos'].index(int(n))] == 'R11' or not j:
                continue
            fm = {q.split('|')[0]: q.split('|') for q in j.get('gl', {})}
            ex += [v[0] for i, v in enumerate(j.get('v', [])) if (y.get('v') or [1] * 9)[i] == 0] + [v[0] for i, v in enumerate(j.get('kv', [])) if (y.get('w') or [0] * 9)[i]] + [v[0] for b in y.get('l', []) for v in j.get('v', []) if v[0].lower() in fm.get(b.lstrip('*'), [])]
        ck('어휘 = 다시 풀 때 틀렸거나 눌러 본 것', [x[0] for x in r['vo']] == list(dict.fromkeys(ex))[:20] and len(ex) >= 5 and all(len(set(x[1])) == 3 and all(x[1]) for x in r['vo']), ([x[0] for x in r['vo']], ex))
        ck('빈 저장 = 아직 시작 전', cs(HN, O5, {}) == {'ok': True, 'now': NOW} and co(HN, O5)['me']['s'] == 0)
        ck('자동 저장', cs(HN, O5, {'pick': {'0': 3, '77': 1, '1': 8}, 'vp': {'0': 1, '99': 1}}) == {'ok': True, 'now': NOW})
        x = co(HN, O5)
        ck('이어서', x['me']['s'] == 1 and x['me']['pick'][:2] == [3, 0] and x['me']['vp'][0] == 1 and x['me']['la'] == x['now'] and x['it'] == r['it'] and x['vo'] == r['vo'], x['me'])
        # 종이와 앱이 같은 차례(메인 12-30): 뽑은 것의 it · vs · va = 앱의 it · vo · va
        z = s('lec_omr_sheet', {'p_id': O5, 'p_sids': [HN], 'p_kind': 'chk'})['items'][0]
        x = cs(HN, O5, {'pick': {str(i): 1 for i in range(8)}, 'end': 1})
        ck('내기', x['me']['s'] == 2 and x['res']['n'] == 8 and x['res']['vn'] == len(r['vo']) and x['res']['ok'] == sum(a == [1] for a in x['a']) and x['res']['vok'] == sum(a == b for a, b in zip(x['va'], x['me']['vp'])) and len(x['ex']) == 8 and all(e['e'] and e['w'] for e in x['ex']), x['res'])
        ck('종이의 vs · va = 앱의 vo · va(값과 차례)', z['vs'] == x['vo'] and z['va'] == x['va'] and len(z['va']) == len(r['vo']), (z['va'], x['va']))
        ck('va = 바른 뜻의 자리 · vo 는 바른 뜻이 먼저', all(a[1] == b[1][k - 1] and sorted(a[1:]) == sorted(b[1]) and a[0] == b[0] for a, b, k in zip(z['vo'], z['vs'], z['va'])), z['vo'])
        ck('종이의 문항 차례 · 정답 = 앱', [('%s %d번' % (y['src'], y['no']), y['f'], y['a']) for y in z['it']] == [(y['src'], y['f'], a) for y, a in zip(x['it'], x['a'])], z['it'][0]['src'])
        r2 = cs(HN, O5, {'pick': {'0': 5}, 'end': 1})
        ck('낸 뒤 바꾸기 = 그대로', (r2['me'], r2['res']) == (x['me'], x['res']))
        ck('낸 것은 목록에서 빠짐', st(HN, 'lec_more')['chk'] == [] and op(HN, O5)['chk']['s'] == 2)
        p.evaluate("([i, s]) => LecMock.omr.age(i, s, 7)", [O1, JD])
        r = co(JD, O1)
        ck('날짜가 오면 열림', r['ready'] and [x['f'] for x in r['it']] == [18, 31] and [x[0] for x in r['vo']] == ['attach'], (r['ready'], r['vo']))
        z = [(x[0], x[1]) for x in r['vo']]
        v31 = QS['g1_2026_10']['18']['j']['v'][1]
        d = sorted((1, 2, 3), key=lambda i: md(JD + '|attach|%d' % i))
        ck('뜻 셋의 차례 = md5(sid|낱말|자리)', v31[0] == 'attach' and z[0][1] == [v31[i] for i in d], (z, v31))
        c = sorted((md(JD + 'g1_%s_0931' % y), y) for y in ('2023', '2022'))
        ck('같은 번호 먼저 · md5(sid||rk||no) 차례', r['it'][1]['src'] == c[0][1] + '년 9월 고1 31번', (r['it'][1]['src'], c))

        # ---------------------------------------------------------------- 듣기 파일
        def au(sid, f):
            return p.evaluate("([s, f]) => LecMock.fileUrls('lec-aud', [f], T.key(s)).then(function (o) { return !!(o && Object.keys(o).length); })", [sid, 'a11d0000-0100-4000-8000-000000000001/' + f])
        ck('다른 반은 안 열림', not au(GN, 'a.m4a'))
        ck('소리 · 문항 그림은 열린 과제면', au(PG, 'a.m4a') and au(PG, 'q01.webp'))
        ck('해설 그림은 채점한 뒤 · 틀린 번호는 다시 고른 뒤', not au(PG, 'x01.webp') and au(JD, 'x01.webp') and au(JD, 'x02.webp'))
        r = op(HN, O3)['aud']
        ck('여는 답의 해설 그림 = 다시 고른 8번까지', set(r) == {'id', 'n', 'dur', 'at', 'q', 'x'} and r['n'] == 17 == len(r['x']) and 'x' not in op(HN, O1)['aud'])

        # ---------------------------------------------------------------- 반을 옮긴 학생: 채점한 과제는 그대로 보임 · 아직 채점 안 한 것과 숨긴 것은 안 보임
        def cl(sid, c):
            return p.evaluate("([s, c]) => { var d = LecMock.db(), b = []; d.key.forEach(function (x) { if (x.sid === s) { b.push(x.cls); x.cls = Array.isArray(c[0]) ? c[b.length - 1] : c; } }); LecMock.save(d); return b; }", [sid, c])

        def hd(i, v):
            p.evaluate("([i, v]) => { var d = LecMock.db(); d.om.omr.filter(function (x) { return x.id === i; })[0].hidden = v; LecMock.save(d); }", [i, v])
        for sid in (HN, JD):
            b0 = st(sid, 'lec_more')
            g0, n0 = [x for x in b0['omr'] if x['s'] >= 2], [x for x in b0['omr'] if x['s'] < 2]
            was = cl(sid, ['c-zz'])
            b1 = st(sid, 'lec_more')
            ck('반을 옮긴 학생 «%s» = 채점한 과제와 확인 시험은 그대로' % sid.split('|')[0], len(g0) >= 1 and b1['omr'] == g0 and b1['chk'] == b0['chk'], ([(x['id'][-2:], x['s']) for x in b0['omr']], b1.get('err'), [(x['id'][-2:], x['s']) for x in b1.get('omr', [])], b0['chk'], b1.get('chk')))
            ck('  채점한 것은 열리고 안 한 것은 안 열림', op(sid, g0[0]['id'])['ok'] is True and [er(op(sid, x['id'])) for x in n0] == ['none'] * len(n0), n0)
            ck('  다시 고르기도 저장됨', sv(sid, g0[0]['id'], {'fix': {}})['ok'] is True)
            hd(g0[0]['id'], True)
            ck('  숨기면 안 보임', g0[0]['id'] not in [x['id'] for x in st(sid, 'lec_more')['omr']] and er(op(sid, g0[0]['id'])) == 'none')
            hd(g0[0]['id'], False)
            cl(sid, was)
            ck('  반을 되돌리면 처음과 같음', st(sid, 'lec_more') == b0)
        ck('  소리도 채점한 과제면', au(JD, 'a.m4a'))
        was = cl(JD, ['c-zz'])
        ck('  반을 옮긴 뒤 소리와 해설 그림', au(JD, 'a.m4a') and au(JD, 'x01.webp'))
        cl(JD, was)

        # ---------------------------------------------------------------- 선생님(원장님)
        r = s('lec_omr_box')
        ck('보관함', [x['kd'] for x in r['rows']] == ['mock'] * 6 + ['own', 'own', 'book'] and set(r['rows'][0]) == {'id', 'kd', 'rk', 'g', 'y', 'm', 'title', 'n', 'no1', 'mins', 'q', 'qn', 'au', 'by', 'mine'} and r['rows'][0]['q'] == 18 == len(r['rows'][0]['qn']) and r['rows'][0]['au'] is True, [(x['kd'], x['q'], x['au']) for x in r['rows']])
        r = s('lec_omr_key_get', {'p_id': I['BOOK']})
        ck('정답 보기', r['ans'][2] == '2,4' and r['ans'][6] == '*' and r['used'] == 1 and r['mine'] is True and set(r) == {'ok', 'id', 'kd', 'title', 'g', 'no1', 'n', 'ans', 'ty', 'p3', 'mins', 'used', 'mine'}, r)
        r = s('lec_omr_list')
        rows = {x['id']: x for x in r['rows']}
        ck('목록 여섯', set(rows) == {O1, O2, O3, O4, O5, O6} and set(r['rows'][0]) == {'id', 'key', 'title', 'kd', 'n', 'no', 'nos', 'mins', 'cls', 'on', 'due', 'hidden', 't', 'd', 'all', 'by', 'mine'}, list(rows))
        ck('채점 여섯 · 푸는 중 하나 · 안 함 둘', (rows[O3]['d'], rows[O3]['t'], rows[O3]['all']) == (6, 7, 9), rows[O3])
        r = s('lec_omr_staff', {'p_id': O3})
        R = {x['sid']: x for x in r['rows']}
        ck('결과 아홉 줄', sorted(R) == sorted([HN, BD, PG, SB, JD, GW, GR, SE, GN]) and sorted(x['s'] for x in r['rows']) == [0, 0, 1, 2, 2, 3, 3, 3, 3], [(x['sid'], x['s']) for x in r['rows']])
        ck('결과 칸', all(set(x) == {'sid', 'name', 'cls', 'cid', 's', 'clk', 'used', 'pz', 'late', 'at', 'ok', 'n', 'p', 'lok', 'lpt', 'pt', 'gr', 'bad', 'left', 'wy', 'chk'} for x in r['rows']), sorted(r['rows'][0]))
        ck('고른 답 셈 = 채점한 여섯', len(r['dist']) == 45 and all(len(v) == 6 and sum(v) == 6 for v in r['dist'].values()), r['dist'].get('31'))
        w = {n: sum(n in x['bad'] for x in r['rows']) for n in r['nos']}
        top = sorted((-w[n], n) for n in w if w[n])[:5]
        ck('많이 틀린 다섯의 카드(카드가 있는 것만)', sorted(map(int, r['cards'])) == sorted(n for _, n in top if str(n) in QS['g1_2025_09']), (list(r['cards']), top))
        CZ = lambda *a: {q: sum(str(y)[:1] == q for w_ in a for y in (w_ or {}).values()) for q in 'vslotm'}   # 막힌 곳 → 갈래마다의 수
        ck('막힌 곳 = 정한 이름뿐', all(y in WYN for q in r['rows'] for y in (q['wy'] or {}).values()), [q['wy'] for q in r['rows']])
        ck('이바다의 막힌 곳', CZ(R[BD]['wy']) == {'v': 2, 's': 1, 'l': 4, 'o': 2, 't': 0, 'm': 1}, R[BD]['wy'])
        no = [n for n in R[BD]['bad'] if str(n) not in QS['g1_2025_09']]
        ck('  지문 자료가 없는 문항은 까닭을 안 셈', R[BD]['left'] == [] and len(no) == 3 == len(R[BD]['bad']) - len(R[BD]['wy']) and not {str(n) for n in no} & set(R[BD]['wy']), (R[BD]['bad'], no, R[BD]['left']))
        ck('비운 것 넷 + 시간 뒤에 맞힌 것 여섯 = 시간', CZ(R[SB]['wy'])['t'] == 10 and R[SE]['wy'] == {}, R[SB]['wy'])
        ck('다시 안 고름 = 안 셈', R[GR]['wy'] == {} and R[GR]['left'] == R[GR]['bad'] and len(R[GR]['bad']) == 20 and R[GR]['clk'] is False, R[GR])
        ck('확인 시험 칸', R[BD]['chk']['s'] == 2 and R[BD]['chk']['pr'] is True and R[BD]['chk']['ok'] is not None and R[SE]['chk'] is None and R[JD]['wy'] is None, R[BD]['chk'])
        r = s('lec_omr_stu', {'p_sid': BD})
        ck('유형 셈(이바다 = 지난 회차 없음)', r['name'] == '이바다' and r['n'] == 1 == len(r['list']) and [x['g'] for x in r['g']] == ['l', 'c', 'i', 'f', 'g', 'd'] and sum(x['n'] for x in r['g']) == 45 == sum(x['n'] for x in r['ty']) == r['it'] and sum(x['w'] for x in r['g']) == 13 == r['list'][0]['w'], r.get('g'))
        ck('이바다의 막힌 곳 = 결과 표의 것 = 유형마다의 합', r['list'][0]['wy'] == R[BD]['wy'] and {q: sum(y['c'].get(q, 0) for y in r['ty']) for q in WYN} == {q: list(R[BD]['wy'].values()).count(q) for q in WYN} and r['wk'] is None and r['ex'] == {} and (r['list'][0]['m'], r['list'][0]['f']) == (9, True), (r['list'][0], r['ty']))
        KN = lambda bad, wy: [sum(str(n) in wy for n in bad if int(n) >= 18), sum(int(n) >= 18 for n in bad)]   # 틀린 독해 문항 [까닭을 아는 수, 모두] · 듣기(1~17번)는 안 셈
        ck('kn = 틀린 독해 문항 가운데 까닭을 아는 수', r['list'][0]['kn'] == KN(R[BD]['bad'], R[BD]['wy']) and r['list'][0]['kn'][1] < r['list'][0]['w'], (r['list'][0]['kn'], R[BD]['bad'], R[BD]['wy']))
        r = s('lec_omr_stu', {'p_sid': PG})
        ck('문제집 = 시계 없음 0 · 달 null · 45문항 모의고사 아님', [(x['used'], x['m'], x['f'], x['n']) for x in r['list'] if x['id'] == O4] == [(0, None, False, 18)] and r['n'] == 3 and r['it'] == 108, r['list'])
        ck('없는 학생', er(s('lec_omr_stu', {'p_sid': 'zz'})) == 'none')
        # 인쇄
        BAD = [8, 21, 24, 29, 31, 33, 35, 36, 38, 40]
        b0 = s('lec_omr_staff', {'p_id': O3})
        r = s('lec_omr_sheet', {'p_id': O3, 'p_sids': [HN, JD, GW], 'p_kind': 'err'})
        ck('오답 카드 · 채점 안 한 학생은 빠짐', [x['name'] for x in r['items']] == ['김하늘', '한겨울'] and sorted([y['no'] for y in r['items'][0]['it']] + r['items'][0]['rest']) == BAD and r['items'][0]['rest'] == [8, 33], [(x['name'], x['rest']) for x in r['items']])
        ck('오답 카드는 뽑은 때를 안 적음', s('lec_omr_staff', {'p_id': O3}) == b0)
        r = s('lec_omr_sheet', {'p_id': O3, 'p_sids': [HN], 'p_kind': 'chk'})
        x = r['items'][0]
        ck('확인 시험지', r['kind'] == 'chk' and set(x) == {'sid', 'name', 'cls', 'it', 'rest', 'vo', 'vs', 'va'} and sorted([y['f'] for y in x['it']] + x['rest']) == BAD and all(y['a'] and y['q']['e'] for y in x['it']), x['rest'])
        r = co(HN, O3)
        ck('뽑으면 이레 전에도 열림', r['ready'] and [c['chk']['pr'] for c in s('lec_omr_staff', {'p_id': O3})['rows'] if c['sid'] == HN] == [True])
        ck('학생이 보는 문항 · 어휘 = 종이', [y['src'] for y in r['it']] == ['%s %d번' % (y['src'], y['no']) for y in x['it']] and r['vo'] == x['vs'], r['vo'])
        ck('같은 글이 두 번 안 나옴', len({y['q']['s'][0] for y in r['it']}) == len(r['it']) == 9)
        r = s('lec_omr_sheet', {'p_id': O3, 'p_sids': [SE, BD, HN]})
        ck('보낸 차례대로 · 다 맞은 학생은 빈 줄', [(y['name'], len(y['it'])) for y in r['items']][0] == ('서은별', 0) and [y['sid'] for y in r['items']] == [SE, BD, HN] and r['items'][0]['rest'] == [] == r['items'][0]['vo'], [y['name'] for y in r['items']])
        ck('p_sids 없음 · 모르는 종류 = input', [s('lec_omr_sheet', {'p_id': O3, 'p_sids': a, 'p_kind': b}).get('f') for a, b in ((None, 'chk'), ([], 'chk'), ([HN], 'zz'))] == ['sids', 'sids', 'kind'])
        # 넣기 · 고치기 · 지우기
        new = {'kd': 'book', 'title': ' 새 문제집 ', 'g': '고1', 'no1': 11, 'n': 4, 'ans': ['1', '2,3', '*', '-'], 'ty': ['R13', 'R05', '', ''], 'mins': None}
        kput = lambda **z: s('lec_omr_key_put', {'p_d': dict(new, **z)})
        kid = kput().get('id')
        g = s('lec_omr_key_get', {'p_id': kid})
        ck('정답 넣기', g['title'] == '새 문제집' and g['no1'] == 11 and g['n'] == 4 and g['ans'] == new['ans'] and g['g'] == '고1' and g['used'] == 0, g)
        for nm, z in (('빈 제목', {'title': '  '}), ('긴 제목', {'title': '가' * 61}), ('답 꼴', {'ans': ['6', '1', '1', '1']}), ('문항 수', {'n': 5}), ('유형', {'ty': ['R99', '', '', '']}), ('첫 번호', {'no1': 0}), ('학년', {'g': '고9'}), ('모의고사는 새로 못 만듦', {'kd': 'mock'})):
            ck('정답 넣기 막음 · ' + nm, er(kput(**z)) == 'input')
        x = kput(ans=['3, 2', '1,1', '', '1'], ty='R13', no1=501)['id']
        z = s('lec_omr_key_get', {'p_id': x})
        ck('정답은 차례와 겹침을 스스로 바로잡음 · 유형 하나 = 모두 · 첫 번호 501', (z['ans'], z['ty'], z['no1']) == (['2,3', '1', '', '1'], ['R13'] * 4, 501) and s('lec_omr_key_del', {'p_id': x}) == {'ok': True}, z)
        put = {'key': kid, 'title': '새 과제', 'nos': [13, 11, 12, 12], 'mins': None, 'cls': ['c-g1a'], 'on': '2026-12-29', 'due': '2027-01-05', 'hidden': False}
        oput = lambda **z: s('lec_omr_put', {'p_d': dict(put, **z)})
        nid = oput().get('id')
        z = [x for x in s('lec_omr_list')['rows'] if x['id'] == nid]
        ck('과제 올리기', z and (z[0]['no'], z[0]['n'], z[0]['all'], z[0]['t']) == ('11~13', 3, 5, 0), z)
        ck('학생에게 보임', nid in [x['id'] for x in st(HN, 'lec_more')['omr']])
        for nm, z in (('없는 번호', {'nos': [1]}), ('빈 번호', {'nos': []}), ('시간', {'mins': 3}), ('반 없음', {'cls': []}), ('없는 반', {'cls': ['zz']}), ('날', {'on': 'x'}), ('마감이 앞', {'due': '2026-12-01'})):
            ck('과제 막음 · ' + nm, er(oput(**z)) == 'input')
        ck('없는 정답 묶음', er(oput(key=I['O1'])) == 'none')
        ck('쓰인 묶음은 문항 수 · 첫 번호를 못 바꿈 · 못 지움', [er(x) for x in (kput(id=kid, n=3, ans=['1', '2', '3'], ty=['', '', '']), kput(id=kid, no1=12), s('lec_omr_key_del', {'p_id': kid}))] == ['used'] * 3)
        ck('시작 전에는 번호를 바꿀 수 있음', oput(id=nid, nos=[11, 12])['ok'])
        sv(HN, nid, {'start': 1, 'pick': {'11': 1, '12': 5}, 'end': 1})
        ck('시작한 뒤 = tried(이름은 됨)', er(oput(id=nid, nos=[11])) == 'tried' and oput(id=nid, nos=[11, 12], title='이름만', due=None)['ok'])
        ck('정답을 고치면 다시 셈', op(HN, nid)['res']['ok'] == 1 and kput(id=kid, ans=['1', '5', '*', '-'])['ok'] and op(HN, nid)['res']['ok'] == 2)
        ck('숨기면 안 보임', oput(id=nid, nos=[11, 12], hidden=True)['ok'] and er(op(HN, nid)) == 'none')
        ck('다시 풀게 하기', s('lec_omr_redo', {'p_id': O1, 'p_sid': JD}) == {'ok': True} and op(JD, O1)['me']['s'] == 0 and op(JD, O1)['chk'] is None and er(s('lec_omr_redo', {'p_id': O1, 'p_sid': GN})) == 'none' == er(s('lec_omr_redo', {'p_id': O1, 'p_sid': JD})))
        ck('지우기', s('lec_omr_del', {'p_id': nid}) == {'ok': True} and er(s('lec_omr_del', {'p_id': nid})) == 'none' and s('lec_omr_key_del', {'p_id': kid}) == {'ok': True})
        ck('모의고사 정답은 못 지움', er(s('lec_omr_key_del', {'p_id': I['K6']})) == 'mock')
        ck('학생 부름으로 선생님 함수 = 401', p.evaluate("() => { try { LecMock.rpc('lec_omr_box', {}); return 0; } catch (e) { return e.status; } }") == 401)

        # ---------------------------------------------------------------- 다른 선생님(Joey = 고1 A반)
        me('Joey')
        r = {x['id']: x for x in s('lec_omr_list')['rows']}
        ck('Joey 목록', set(r) == {O1, O2, O3, O4, O5} and r[O3]['all'] == 5 and (r[O3]['mine'], r[O4]['mine']) == (False, True), [(x[-1], r[x]['all'], r[x]['mine']) for x in r])
        r = s('lec_omr_staff', {'p_id': O3})
        ck('Joey 결과 = 자기 반만', sorted(x['sid'] for x in r['rows']) == sorted(G1) and all(sum(v) == 3 for v in r['dist'].values()), [x['name'] for x in r['rows']])
        ck('Joey 남의 반', [er(x) for x in (s('lec_omr_staff', {'p_id': O6}), s('lec_omr_stu', {'p_sid': GW}), s('lec_omr_redo', {'p_id': O3, 'p_sid': GW}))] == ['none', 'forbidden', 'none'] and s('lec_omr_sheet', {'p_id': O3, 'p_sids': [GW], 'p_kind': 'err'})['items'] == [])
        ck('Joey 남의 것 고치기 · 지우기', [er(x) for x in (oput(id=O3), s('lec_omr_del', {'p_id': O3}), kput(id=I['OWN']), s('lec_omr_key_put', {'p_d': {'id': I['K1'], 'title': 'x'}}))] == ['owner'] * 4)
        ck('Joey 의 mine = 자기 것만(모의고사는 아님)', all(x['mine'] == (x['kd'] != 'mock' and x['by'] == 'Joey') for x in s('lec_omr_box')['rows']) and s('lec_omr_staff', {'p_id': O3})['mine'] is False and s('lec_omr_key_get', {'p_id': I['K1']})['mine'] is False)
        ck('Joey 자기 반에만', er(oput(key=I['K1'], cls=['c-g2b'])) == 'cls' and oput(key=I['K1'])['ok'])
        ck('Joey 안 쓴 자기 자료 지우기', s('lec_omr_key_del', {'p_id': I['FREE']}) == {'ok': True})
        p.evaluate('() => LecMock.staff.setMe(null)')
        ck('선생님이 아님', [er(s(f, a)) for f, a in (('lec_omr_box', {}), ('lec_omr_list', {}), ('lec_omr_put', {'p_d': put}), ('lec_omr_staff', {'p_id': O3}), ('lec_omr_sheet', {'p_id': O3, 'p_sids': []}))] == ['forbidden'] * 5)
        me('Benjamin', True)

        # ---------------------------------------------------------------- 학생으로 보기 · 해 보기
        q = page(br, '&omr=1&lis=1')
        see = lambda fn, **a: q.evaluate("([s, f, a]) => LecMock.see(s, f, a)", [HN, fn, a])
        tr = lambda fn, z, **a: q.evaluate("([s, f, a, z]) => LecMock.seeTry(s, f, a, z)", [HN, fn, a, z])
        see('lec_omr_open', p_id=O1)
        d0 = q.evaluate('() => JSON.stringify(LecMock.db().om)')
        ck('보기 = 읽기만', see('lec_omr_open', p_id=O3)['r']['res']['ok'] == 35 and see('lec_omr_chk_open', p_id=O5)['r']['ready'] and er(see('lec_omr_save', p_id=O1, p_d={'start': 1})) == 'fn')
        r = tr('lec_omr_save', {}, p_id=O1, p_d={'start': 1, 'clk': 1, 'pick': {'1': 3}})
        ck('해 보기 시작 = 상태에 담김', r['r']['me']['s'] == 1 and [x['omr'] for x in r['st']['omr']] == [O1], r)
        r = tr('lec_omr_save', r['st'], p_id=O1, p_d={'end': 1})
        ck('해 보기 이어서 채점', r['r']['res']['ok'] == 1 and r['r']['chk']['n'] == 18 and [x['omr'] for x in r['st']['chk']] == [O1], r['r']['chk'])
        r2 = tr('lec_omr_open', r['st'], p_id=O1)
        ck('해 보기 다시 열기', r2['r']['me']['s'] == 2 and r2['r']['chk'] == r['r']['chk'])
        r = tr('lec_omr_chk_save', {}, p_id=O5, p_d={'pick': {'0': 1}, 'end': 1})
        ck('해 보기 확인 시험', r['r']['me']['s'] == 2 and 'chk' in r['st'])
        ck('아무것도 안 남음', q.evaluate('() => JSON.stringify(LecMock.db().om)') == d0)

        # ---------------------------------------------------------------- 화면이 부르는 길(Lec.*)
        r = q.evaluate("([s, i]) => { var L = window.Lec, k = T.key(s); return Promise.all([L.omrOpen(k, i), L.omrSave(k, i, { start: 1, clk: 1 }, { keepalive: true }), L.omrChk(k, i), L.omrChkSave(k, i, {}), L.more(k)]); }", [HN, O1])
        ck('Lec.omrOpen · omrSave · omrChk · omrChkSave', r[0]['ok'] and r[1]['me']['run'] is True and er(r[2]) == 'none' == er(r[3]) and len(r[4]['omr']) == 5, r[1:4])
        ck('화면 오류 없음', not p.bad and not q.bad, (p.bad, q.bad))

        # ---------------------------------------------------------------- 서버의 답과 칸 이름 · 꼴이 같음(새로 연 자료에서 차례대로)
        z = page(br)
        t = lambda sid, fn, **a: z.evaluate("([s, f, a]) => { a.p_key = T.key(s); return LecMock.rpc(f, a); }", [sid, fn, a])
        f = lambda fn, a=None: z.evaluate('([f, a]) => T.s(f, a)', [fn, a or {}])
        v = lambda d, i=O1: t(HN, 'lec_omr_save', p_id=i, p_d=d)
        mo = lambda sid: {k: x for k, x in t(sid, 'lec_more').items() if k in ('omr', 'chk')}
        G = [('lec_more · 시작 전', mo(JD)), ('lec_more · 확인 시험이 열린 뒤', mo(HN)), ('lec_omr_open · 시작 전', t(HN, 'lec_omr_open', p_id=O1)), ('lec_omr_open · 시작 전', t(JD, 'lec_omr_open', p_id=O4)),
             ('lec_omr_save · 시작', v({'start': 1, 'clk': 1})), ('lec_omr_save · 답 저장', v({'pick': {'1': 3}, 'used': 0})), ('lec_omr_save · 멈춤', v({'run': 0})), ('lec_omr_save · 이어 감', v({'run': 1})),
             ('lec_omr_open · 푸는 중', t(HN, 'lec_omr_open', p_id=O1)), ('lec_omr_save · 채점', v({'end': 1})), ('lec_omr_save · 다시 고르기', v({'fix': {'2': {'p': 1}, '18': {'p': 1, 'e': 0, 'v': [1, 0, 1]}}})),
             ('lec_omr_save · 다시 고르기 · 어법', v({'fix': {'29': {'p': 1}}})), ('lec_omr_save · 어법 두 걸음', v({'stp': {'29': {'v': [1, 0]}}})), ('lec_omr_open · 다시 고르는 중', t(HN, 'lec_omr_open', p_id=O1)),
             ('lec_omr_save · 시작', t(BD, 'lec_omr_save', p_id=O1, p_d={'start': 1, 'clk': 1})), ('lec_omr_save · 채점', t(BD, 'lec_omr_save', p_id=O1, p_d={'end': 1})), ('lec_omr_save · 새 차례 · 다시 고르기', t(BD, 'lec_omr_save', p_id=O1, p_d={'fix': {'20': {'p': 1, 'e': 0, 'l': []}}})),
             ('lec_omr_save · 새 차례 · 어휘 둘과 문장 뜻', t(BD, 'lec_omr_save', p_id=O1, p_d={'stp': {'20': {'w': [0, 0], 'm': 0}}})), ('lec_omr_open · 새 차례 도중', t(BD, 'lec_omr_open', p_id=O1)), ('lec_omr_save · 새 차례 · 근거', t(BD, 'lec_omr_save', p_id=O1, p_d={'stp': {'20': {'g': '글', 'k': 1}}})),
             ('lec_omr_open · 다 함', t(HN, 'lec_omr_open', p_id=O5)), ('lec_omr_open · 다 함', t(HN, 'lec_omr_open', p_id=O4)), ('lec_omr_chk_open · 이레 전', t(HN, 'lec_omr_chk_open', p_id=O3)), ('lec_omr_chk_open · 시작 전', t(HN, 'lec_omr_chk_open', p_id=O5)),
             ('lec_omr_chk_save · 자동 저장', t(HN, 'lec_omr_chk_save', p_id=O5, p_d={'pick': {'0': 1}})), ('lec_omr_chk_save · 내기', t(HN, 'lec_omr_chk_save', p_id=O5, p_d={'end': 1})),
             ('lec_omr_box', f('lec_omr_box')), ('lec_omr_key_get', f('lec_omr_key_get', {'p_id': I['BOOK']})), ('lec_omr_key_get', f('lec_omr_key_get', {'p_id': I['K1']})), ('lec_omr_list', f('lec_omr_list')),
             ('lec_omr_staff', f('lec_omr_staff', {'p_id': O3})), ('lec_omr_staff', f('lec_omr_staff', {'p_id': O4})), ('lec_omr_stu', f('lec_omr_stu', {'p_sid': HN})), ('lec_omr_stu', f('lec_omr_stu', {'p_sid': JD})), ('lec_omr_stu', f('lec_omr_stu', {'p_sid': GN})), ('lec_omr_stu', f('lec_omr_stu', {'p_sid': GR})), ('lec_omr_new', f('lec_omr_new', {'p_sid': HN, 'p_g': 'i'})), ('lec_omr_vset', f('lec_omr_vset', {'p_sid': HN})),
             ('lec_omr_sheet · 오답 시험지', f('lec_omr_sheet', {'p_id': O3, 'p_sids': [HN, SE], 'p_kind': 'err'})), ('lec_omr_sheet · 확인 시험지', f('lec_omr_sheet', {'p_id': O3, 'p_sids': [HN, SE, GR]}))]
        x = f('lec_omr_key_put', {'p_d': {'kd': 'book', 'title': '새 책', 'ans': ['1', '2']}})
        y = f('lec_omr_put', {'p_d': {'key': x['id'], 'cls': ['c-g1a']}})
        G += [('lec_omr_key_put · 문제집 새로', x), ('lec_omr_put · 새로 · 전체 70분', y), ('lec_omr_put · 문제집', y), ('오류', f('lec_omr_key_del', {'p_id': x['id']})), ('lec_omr_del', f('lec_omr_del', {'p_id': y['id']})),
              ('lec_omr_key_del', f('lec_omr_key_del', {'p_id': x['id']})), ('lec_omr_redo', f('lec_omr_redo', {'p_id': O1, 'p_sid': HN})), ('오류', t(HN, 'lec_omr_open', p_id=O6)), ('오류 input', f('lec_omr_put', {'p_d': {'key': I['K1'], 'cls': ['c-g1a'], 'mins': 3}}))]
        for k, x in G:
            ck('서버와 같은 꼴 · ' + k, not fit(SHAPE[k], x), fit(SHAPE[k], x)[:4])
        ck('모든 꼴을 견줌', {k for k, x in G} == set(SHAPE), set(SHAPE) - {k for k, x in G})
        ck('제목 · 번호 · 날을 안 보내도 올라감 · 쓰인 답안지 = used · 틀린 칸 = input 과 f', G[-9][1]['ok'] and G[-6][1]['err'] == 'used' and G[-1][1] == {'ok': False, 'err': 'input', 'f': 'mins'}, G[-1])

        # ---------------------------------------------------------------- 서버 글 검수(12-30)에서 나온 규칙 셋(새로 연 자료)
        w = page(br)
        t = lambda sid, fn, **a: w.evaluate("([s, f, a]) => { a.p_key = T.key(s); return LecMock.rpc(f, a); }", [sid, fn, a])
        f = lambda fn, a=None: w.evaluate('([f, a]) => T.s(f, a)', [fn, a or {}])
        pr = lambda sid, i: f('lec_omr_sheet', {'p_id': i, 'p_sids': [sid], 'p_kind': 'chk'})['items'][0]
        # 1) 다시 고를 문항이 남은 채 뽑아도 어휘가 굳지 않음 · 하나도 안 남으면 그때 굳음
        x = pr(GR, O3)
        r = t(GR, 'lec_omr_open', p_id=O3)
        lf, q3 = r['res']['left'], r['q']
        cv = [n for n in lf if str(n) in q3 and q3[str(n)].get('v') and n != 29]
        wd = lambda a: list(dict.fromkeys(v[0] for n in a for v in q3[str(n)]['v']))[:20]
        fx = lambda a: t(GR, 'lec_omr_save', p_id=O3, p_d={'fix': {str(n): {'p': 1, 'e': 1, 'v': [0, 0, 0]} for n in a}})
        ck('다시 안 고른 채 뽑음 = 어휘 없음', x['vo'] == [] == x['vs'] and x['it'], x['vo'])
        fx(cv[:2])
        a, b = t(GR, 'lec_omr_chk_open', p_id=O3)['vo'], pr(GR, O3)
        ck('뽑은 뒤에 틀린 어휘도 앱과 종이에 나옴', [v[0] for v in a] == wd(cv[:2]) and len(a) >= 4 and b['vs'] == a and len(b['va']) == len(a), [v[0] for v in a])
        ck('남아 있으면 적지 않음', w.evaluate("([i, s]) => LecMock.db().om.chk[i + '|' + s].vo", [O3, GR]) is None)
        fx(lf)
        a = t(GR, 'lec_omr_chk_open', p_id=O3)
        ck('다 고르면 모두 나오고 그때 적음', a['vo'] and [v[0] for v in a['vo']] == wd(cv) and len(w.evaluate("([i, s]) => LecMock.db().om.chk[i + '|' + s].vo", [O3, GR])) == len(a['vo']) == len(a['me']['vp']), [v[0] for v in a['vo']])
        ck('적은 뒤에는 그대로', pr(GR, O3)['vs'] == a['vo'] == t(GR, 'lec_omr_chk_open', p_id=O3)['vo'])
        ck('첫 답을 저장하면 적음(남아 있어도)', pr(HN, O3)['vs'] == t(HN, 'lec_omr_chk_open', p_id=O3)['vo'] and t(HN, 'lec_omr_chk_save', p_id=O3, p_d={'pick': {'0': 1}})['ok']
           and w.evaluate("([i, s]) => LecMock.db().om.chk[i + '|' + s].vo", [O3, HN]) is not None)
        # 2) «시간» 수 = 끝에는 맞고 제한 시간 안의 답으로는 틀린 문항(뺄셈이 아님)
        t(JD, 'lec_omr_save', p_id=O1, p_d={'start': 1, 'clk': 1})
        w.context.clock.set_fixed_time(NOW + 5000)
        pk = {str(n): A1[n] for n in A1}
        pk.update({'2': wrong(2), '5': wrong(5)})
        at = {str(n): 60 * n for n in A1}
        at.update({'2': 4300, '3': 4290, '5': 4280})
        r = t(JD, 'lec_omr_save', p_id=O1, p_d={'pick': pk, 'at': at, 'lp': {'2': A1[2], '3': 0, '5': A1[5]}, 'end': 1})
        z = [y for y in f('lec_omr_staff', {'p_id': O1})['rows'] if y['sid'] == JD][0]
        ck('시간 안 44 → 끝 43 · 늦게 맞힌 것 하나 = 시간 1', (r['res']['lok'], r['res']['ok']) == (44, 43) and len(z['wy']) == 1 and z['wy']['3'][0] == 't', (r['res']['lok'], r['res']['ok'], z['wy']))
        # 4) 아직 채점하지 않은 과제의 문항은 확인 시험에 안 나옴(다른 회차가 모두 나갔을 때도)
        L, N = f('lec_omr_list')['rows'], {}
        for y in f('lec_omr_box')['rows']:
            if y['kd'] == 'mock' and not any(o['key'] == y['id'] and 'c-g1a' in o['cls'] for o in L):
                N[y['y']] = f('lec_omr_put', {'p_d': {'key': y['id'], 'cls': ['c-g1a']}}).get('id')
        ck('회차 모두 내보냄(둘째 벌 두 회차 · 연습 자료의 앞 네 회차는 서로 같은 글이라 견줄 수 없음)', sorted(N) == [2022, 2023] and all(N.values()), N)
        t(PG, 'lec_omr_save', p_id=O1, p_d={'start': 1})
        r = t(PG, 'lec_omr_save', p_id=O1, p_d={'end': 1})
        ck('안 푼 과제뿐이면 확인 시험을 안 만듦', len(r['res']['bad']) == 45 and r['chk'] is None and pr(PG, O1)['it'] == [], r['chk'])
        t(PG, 'lec_omr_save', p_id=N[2023], p_d={'start': 1})
        r = t(PG, 'lec_omr_save', p_id=N[2023], p_d={'end': 1})
        a, b = pr(PG, N[2023]), pr(PG, O1)
        ck('채점한 과제에서만 나옴', r['chk'] and a['it'] and {y['src'] for y in a['it']} == {'2026년 10월 고1'} and {y['src'] for y in b['it']} == {'2023년 9월 고1'}, ({y['src'] for y in a['it']}, {y['src'] for y in b['it']}))
        ck('화면 오류 없음(새 규칙)', not w.bad, w.bad)

        # ---------------------------------------------------------------- 근거 쓰기: fix 의 k · g → fx · 결과의 wr(새로 연 자료)
        w = page(br)
        t = lambda sid, fn, **a: w.evaluate("([s, f, a]) => { a.p_key = T.key(s); return LecMock.rpc(f, a); }", [sid, fn, a])
        f = lambda fn, a=None: w.evaluate('([f, a]) => T.s(f, a)', [fn, a or {}])
        fx = lambda d, **z: t(JD, 'lec_omr_save', p_id=O1, p_d=dict({'fix': d}, **z))
        t(JD, 'lec_omr_save', p_id=O1, p_d={'start': 1, 'fix': {'20': {'p': 1, 'k': 4, 'g': '너무 일러요'}}})
        r = t(JD, 'lec_omr_save', p_id=O1, p_d={'end': 1})
        ck('채점 전에 온 근거는 안 들어감', r['fx'] == {} and len(r['res']['left']) == 45)
        ck('카드에 kw · k 가 실려 감(해설은 아직 없음)', r['q']['41']['k'] == [2, 5, 8] and len(r['q']['41']['kw']) == 2 and 'e' not in r['q']['41'], r['q']['41'].get('kw'))
        ck('p 없이 온 k · g 는 안 들어감', fx({'20': {'k': 4, 'g': '글'}, '21': {'p': 9, 'g': '글'}})['fx'] == {})
        r = fx({'20': {'p': 5, 'e': 1, 'v': [1, 1, 1], 'k': 4, 'g': '  You should\n\t뒤에   할 일이\x07나와서 '}})
        ck('k · g · 줄바꿈과 제어 글자는 빈칸 하나 · 앞뒤 빈칸 없앰', r['fx'] == {'20': {'p': 5, 'a': [5], 'r': 1, 'e': 1, 'v': [1, 1, 1], 'k': 4, 'g': 'You should 뒤에 할 일이 나와서', 'c': 't'}}, r['fx'])
        r = fx({'20': {'p': 1, 'k': 6, 'g': '바꾼 글'}}, stp={'20': {'k': 6, 'g': '바꾼 글'}})
        ck('처음 한 번만 · stp 로는 못 보냄', (r['fx']['20']['k'], r['fx']['20']['g'], r['fx']['20']['p']) == (4, 'You should 뒤에 할 일이 나와서', 5), r['fx'])
        r = fx({'21': {'p': 1, 'k': 6}})
        ck('g 없이 온 뒤에는 g 를 더할 수 없음', 'g' not in fx({'21': {'p': 1, 'g': '나중에'}})['fx']['21'] and r['fx']['21']['k'] == 6)
        r = fx({'22': {'p': 1, 'k': 100, 'g': ' \n '}, '23': {'p': 1, 'k': 'x', 'g': 7}, '24': {'p': 1, 'k': -1, 'g': '가' * 130}, '31': {'p': 1, 'k': 0, 'g': '😀' * 101}, '32': {'p': 1, 'g': None}, '40': {'p': 1, 'k': 4, 'g': '<b>x</b>'}, '41': {'p': 1, 'k': 99, 'g': 'a'}})['fx']
        ck('빈칸뿐 = 빈 글자(모르겠어요) · 범위 밖 k 는 칸 없음', r['22']['g'] == '' and 'k' not in r['22'], r['22'])
        ck('글자가 아닌 g 는 칸 없음', not {'k', 'g'} & set(r['23']) and not {'k', 'g'} & set(r['32']), (r['23'], r['32']))
        ck('100자까지 · 그림 글자도 한 글자', r['24']['g'] == '가' * 100 and r['31']['g'] == '😀' * 100 and r['31']['k'] == 0, (len(r['24']['g']), len(r['31']['g'])))
        ck('꺾쇠는 그대로(화면이 esc) · k 99', r['40']['g'] == '<b>x</b>' and (r['41']['k'], r['41']['g']) == (99, 'a'))
        ty = dict(zip(range(1, 46), KS[0]['ty']))
        ot = [n for n in range(1, 46) if ty[n] not in GEU]
        r = fx({str(n): {'p': 1, 'k': 1, 'g': '글'} for n in ot})['fx']
        ck('다른 유형 = g 없음 · k 는 유형을 안 가림', len(r) == len(ot) == 34 and all('g' not in x and x['k'] == 1 for x in r.values()), (len(r), len(ot)))
        x = t(JD, 'lec_omr_open', p_id=O1)
        ck('다시 열어도 그대로', x['fx']['20']['g'] == 'You should 뒤에 할 일이 나와서' and x['fx']['22']['g'] == '' and 'k' not in x['fx']['23'])
        r = f('lec_omr_staff', {'p_id': O3})
        rk = {z['sid']: i for i, z in enumerate(r['rows'])}
        ck('wr = 많이 틀린 다섯의 카드에 든 것만', set(r['wr']) <= set(r['cards']) and {'21', '31'} <= set(r['wr']) and sorted(r['cards']) == ['21', '29', '31', '36', '40'], (list(r['wr']), list(r['cards'])))
        ck('wr 의 꼴 · rows 의 차례', all(len(z) == 3 and (z[1] is None or isinstance(z[1], int)) and isinstance(z[2], str) for a in r['wr'].values() for z in a) and all([rk[z[0]] for z in a] == sorted(rk[z[0]] for z in a) for a in r['wr'].values()), r['wr'])
        z = w.evaluate("([i, l]) => { const d = LecMock.db(); return l.map(n => Object.keys(d.om.tr).filter(k => k.startsWith(i + '|') && (d.om.tr[k].fix[n] || {}).g != null).map(k => k.slice(i.length + 1)).sort()); }", [O3, sorted(r['cards'])])
        ck('쓴 근거 = 그 문항을 틀리고 글을 쓴 학생 모두 · 같은 글이 되풀이되지 않음', [sorted(y[0] for y in r['wr'].get(n, [])) for n in sorted(r['cards'])] == z and len({z[2] for a in r['wr'].values() for z in a if z[2]}) == sum(1 for a in r['wr'].values() for z in a if z[2]), r['wr'])
        ck('누른 문장은 그 카드의 k 안', all(z[1] is None or z[1] in r['cards'][n]['k'] for n, a in r['wr'].items() for z in a), r['wr'])
        x = t(HN, 'lec_omr_open', p_id=O3)['fx']
        ck('김하늘의 21번 = 새 차례의 끝(누른 문장 · 어휘 둘 · 문장 뜻 · 쓴 근거) · 지문 없는 8번은 근거를 묻지 않음', x['21']['g'] and x['21']['k'] in r['cards']['21']['k'] and x['21']['w'] == [0, 0] and x['21']['m'] == 0 and not {'g', 'w', 'm', 'k'} & set(x['8']), x)
        z = f('lec_omr_key_get', {'p_id': I['K3']})['ans']
        z[20] = '1'   # 21번 답을 1 로 고치면 1 을 고른 학생은 맞은 것이 됨
        f('lec_omr_key_put', {'p_d': {'id': I['K3'], 'ans': z}})
        x = f('lec_omr_staff', {'p_id': O3})
        ck('정답을 고치면 틀린 학생의 것만', all(n in x['cards'] and all(int(n) in [q['bad'] for q in x['rows'] if q['sid'] == y[0]][0] for y in a) for n, a in x['wr'].items()) and '21' not in x['wr'], list(x['wr']))
        ck('쓴 근거가 없는 과제 = 빈 묶음', f('lec_omr_staff', {'p_id': O4})['wr'] == {} == f('lec_omr_staff', {'p_id': O6})['wr'])
        x = t(HN, 'lec_omr_chk_save', p_id=O5, p_d={'fix': {'0': {'p': 1, 'k': 1, 'g': 'x'}}, 'end': 1})
        ck('확인 시험: 채점 뒤 kw 가 옴 · 근거는 안 받음', any('kw' in e for e in x['ex']) and '"g"' not in json.dumps(x), [sorted(e) for e in x['ex']][:3])
        ck('화면 오류 없음(근거 쓰기)', not w.bad, w.bad)

        # ---------------------------------------------------------------- 새 차례(12-30): 다시 고르기 → 어휘 둘과 문장 뜻 → 근거 · 남은 동안 정답도 맞았는지도 안 감
        w = page(br)
        t = lambda sid, fn, **a: w.evaluate("([s, f, a]) => { a.p_key = T.key(s); return LecMock.rpc(f, a); }", [sid, fn, a])
        t(BD, 'lec_omr_save', p_id=O1, p_d={'start': 1}); t(BD, 'lec_omr_save', p_id=O1, p_d={'end': 1})
        sx = lambda **d: t(BD, 'lec_omr_save', p_id=O1, p_d=d)
        hid = lambda r, n: 'e' not in r['q'].get(n, {}) and 'ol' not in r['q'].get(n, {}) and not {'a', 'r', 'v', 'g', 'c'} & set(r['fx'][n]) and r['fx'][n]['nx'] == 1 and int(n) in r['res']['left']
        r = sx(fix={'20': {'p': A1[20], 'e': 0, 'l': ['없는말']}})
        ck('다시 고르기(답은 맞고 한 곳을 틀림) = 이어서 · 정답도 맞음도 안 감', hid(r, '20') and r['fx']['20'] == {'p': A1[20], 'e': 0, 'l': [], 'nx': 1} and r['q'] == {}, (r['fx'], r['q']))
        x = t(BD, 'lec_omr_open', p_id=O1)
        ck('  다시 열어도 안 감', hid(x, '20'), (x['fx'], sorted(x['q']['20'])))
        ck('  어휘가 맞는데 문장 뜻이 없으면 안 받음 · 근거를 먼저 보내도 안 받음', sx(stp={'20': {'w': [0, 0]}})['fx']['20'] == r['fx']['20'] == sx(stp={'20': {'g': '글'}})['fx']['20'])
        r = sx(stp={'20': {'w': [0, 0], 'm': 0}})
        ck('  논리 = 근거가 남음', hid(r, '20') and r['fx']['20']['w'] == [0, 0] and r['fx']['20']['m'] == 0, r['fx'])
        r = sx(stp={'20': {'g': '글', 'k': 1}})
        ck('  근거까지 = 끝 · 정답과 해설과 막힌 곳이 옴', r['fx']['20'] == {'p': A1[20], 'e': 0, 'k': 1, 'l': [], 'w': [0, 0], 'm': 0, 'a': [A1[20]], 'r': 1, 'v': None, 'g': '글', 'c': 'l1'} and 'e' in r['q']['20'] and 20 not in r['res']['left'], r['fx'])
        ck('  끝난 뒤의 것은 안 받음', sx(fix={'20': {'p': 5, 'l': []}}, stp={'20': {'w': [1, 1], 'g': '바꿈'}})['fx'] == r['fx'])
        r = sx(fix={'21': {'p': A1[21], 'e': 1, 'l': []}, '24': {'p': A1[24] % 5 + 1, 'e': 1, 'l': []}})
        ck('  둘 다 맞으면 거기서 끝 · 하나라도 틀리면 이어서', r['fx']['21']['r'] == 1 and 'nx' not in r['fx']['21'] and hid(r, '24') and list(r['q']) == ['21'], (r['fx'], list(r['q'])))
        r = sx(stp={'24': {'w': [0, 2]}})
        ck('  어휘를 틀리면 거기서 끝', r['fx']['24']['c'][0] == 'v' and r['fx']['24']['w'] == [0, 2] and 'm' not in r['fx']['24'], r['fx'])
        ck('화면 오류 없음(새 차례)', not w.bad, w.bad)

        # ---------------------------------------------------------------- 학생 한 명 · 새 지문 시험지 · 틀린 어휘 세트(새로 연 자료)
        w = page(br)
        t = lambda sid, fn, **a: w.evaluate("([s, f, a]) => { a.p_key = T.key(s); return LecMock.rpc(f, a); }", [sid, fn, a])
        f = lambda fn, a=None: w.evaluate('([f, a]) => T.s(f, a)', [fn, a or {}])
        su = lambda sid: f('lec_omr_stu', {'p_sid': sid})
        nw = lambda sid, g, **z: f('lec_omr_new', dict({'p_sid': sid, 'p_g': g}, **z))
        CS = lambda y: CZ(*[z['wy'] for z in y['list']])   # 한 학생의 막힌 곳 = 회차마다 센 것의 합
        x = su(HN)
        pc = {y['g']: round(100 * y['w'] / y['n']) for y in x['g']}
        ck('김하늘 = 그림 1번(6회 · 270문항 · 까닭)', (x['n'], x['it'], CS(x), x['wk']) == (6, 270, {'l': 27, 'v': 12, 's': 8, 'o': 6, 't': 4, 'm': 2}, 'i') and x['cls'], (x['n'], x['it'], CS(x), x['cls']))
        ck('  달마다 논리에서 막힌 수(PAST 손셈) · 틀린 문항은 달마다 줄어듦', [(y['m'], CZ(y['wy'])['l']) for y in x['list'][::-1]] == [(3, 6), (4, 6), (6, 7), (7, 2), (9, 4), (10, 2)] and all(a['w'] < z['w'] for a, z in zip(x['list'], x['list'][1:])) and all(y['f'] and y['n'] == 45 == y['ok'] + y['w'] and y['w'] >= len(y['wy']) for y in x['list']), [(y['m'], y['w'], y['wy']) for y in x['list']])
        ck('  지난 자료에도 kn', all(y['kn'] == [len(y['wy']), y['w']] for y in x['list']), [(y['kn'], len(y['wy']), y['w']) for y in x['list']])
        ck('  유형마다 57 47 44 24 10', [pc[g] for g in 'ifgcdl'] == [57, 47, 44, 24, 10, 0] and x['ex'] == {'l': 8, 'c': 30, 'i': 39, 'f': 50, 'g': 47, 'd': 14}, (pc, x['ex']))
        ck('  틀린 어휘 34 · 예문에 그 낱말', len(x['vo']) == 34 == len({y[0] for y in x['vo']}) and all(len(y) == 3 and y[1] and re.search(r'(?<![a-z])' + y[0] + r'(?![a-z])', y[2].lower()) and '__' not in y[2] for y in x['vo']), [y for y in x['vo'] if not y[2]])
        ck('  새 지문 i 열 문항 · 원장님은 세트를 만들 수 있음', x['nw'] == {'g': 'i', 'n': 10} and x['vs'] is True, x['nw'])
        for sid, nm in ((HN, '김하늘'), (JD, '정단비'), (PG, '박구름'), (BD, '이바다'), (SB, '최새봄')):
            y = su(sid)
            ck('셈이 서로 맞음 · ' + nm, y['n'] == len(y['list']) and y['it'] == sum(z['n'] for z in y['list']) and sum(z['w'] for z in y['g']) == sum(z['w'] for z in y['ty']) == sum(z['w'] for z in y['list']) and sum(z['n'] for z in y['g']) == y['it'] and all(sum(z['c'].get(k, 0) for z in y['ty']) <= sum(list(z['wy'].values()).count(k) for z in y['list']) for k in WYN) and all(sum(z['c'].values()) <= z['w'] for z in y['ty'])
               and all(sum(z['w'] for z in y['ty'] if LG[z['ty']] == q['g']) == q['w'] for q in y['g']) and y['list'] == sorted(y['list'], key=lambda z: z['at'], reverse=True), (y['n'], y['it'], CS(y)))
        top = lambda y: sorted(CS(y).values(), reverse=True)
        lean = lambda y: sum(top(y)) >= 12 and top(y)[0] >= 6 and top(y)[0] - top(y)[1] >= (top(y)[0] + top(y)[1]) ** .5
        x, y, z = su(HN), su(JD), su(PG)
        ck('한쪽으로 쏠림 / 고름(12개 이상) / 더 풀면(12개 아래 · 2회)', lean(x) and not lean(y) and sum(top(y)) >= 12 and y['n'] == 4 and y['wk'] is None and not lean(z) and sum(top(z)) < 12 and z['n'] == 2 and z['ex'] == {}, (CS(x), CS(y), CS(z)))
        r = su(GN)
        ck('푼 것이 없는 학생', (r['n'], r['it'], r['list'], r['ty'], r['g'], r['vo'], r['ex'], r['wk'], r['nw']) == (0, 0, [], [], [], [], {}, None, None), r)
        ck('학생 앱의 과제는 그대로(지난 회차는 안 나옴)', len(t(HN, 'lec_more')['omr']) == 5 and len(f('lec_omr_list')['rows']) == 6 and len(f('lec_omr_box')['rows']) == 9)
        # 새 지문 시험지
        ck('새 지문: 틀린 값', [(r.get('err'), r.get('f')) for r in (nw(HN, 'l'), nw(HN, 'z'), nw(HN, 'i', p_n=0), nw(HN, 'i', p_n=21), nw('zz', 'i'), nw(GN, 'i'))] == [('input', 'g'), ('input', 'g'), ('input', 'n'), ('input', 'n'), ('none', None), ('none', None)])
        ck('  틀린 값으로는 아무것도 안 적음', w.evaluate('() => LecMock.db().om.made.length') == 0)
        a = nw(HN, 'i')
        it = a['st'][0]['it']
        ck('새 지문 열 문항', a['ok'] and a['g'] == 'i' and a['st'][0]['name'] == '김하늘' and a['st'][0]['cls'] == x['cls'] and a['st'][0]['n'] == 10 == len(it) and [(y['ty'], y['no']) for y in it] == sorted((y['ty'], y['no']) for y in it) and all(y['f'] == y['no'] and len(y['a']) == 1 and y['q']['w'] and re.fullmatch(r'202\d년 \d+월 고1', y['src']) for y in it), [(y['ty'], y['src'], y['no']) for y in it])
        ck('  유형을 번갈아 담음', sorted(sum(y['ty'] == q for y in it) for q in ('R04', 'R13', 'R14')) == [3, 3, 4], [y['ty'] for y in it])
        sn = {y['q']['s'][0] for y in t(HN, 'lec_omr_chk_open', p_id=O5)['it']} | {c['j']['s'][0] for c in QS['g1_2025_09'].values()}
        ck('  과제와 확인 시험에 나온 글은 없음', not sn & {y['q']['s'][0] for y in it} and len({y['q']['s'][0] for y in it}) == 10)
        ck('  같은 날 다시 누르면 같은 시험지(문항 수가 달라도)', nw(HN, 'i') == a == nw(HN, 'i', p_n=3) and w.evaluate('() => LecMock.db().om.made.length') == 1 and su(HN)['nw'] == {'g': 'i', 'n': 10})
        day = lambda n: w.context.clock.set_fixed_time(NOW + 86400 * n)
        day(1)
        ck('  새것이 없으면 전에 뽑은 것(다음 날)', [(y['src'], y['no']) for y in nw(HN, 'i')['st'][0]['it']] == [(y['src'], y['no']) for y in it] and su(HN)['nw'] == {'g': 'i', 'n': 10})
        day(0)
        dr = lambda **z: [(y['src'], y['no']) for y in nw(JD, 'i', **z)['st'][0]['it']]
        a = dr(p_n=4)
        day(1)
        b = dr(p_n=20)
        day(2)
        c = dr(p_n=4)
        day(3)
        ck('  다음 날 = 남은 새것만 · 다 쓰면 오래전에 뽑은 것부터', len(a) == 4 == len(c) and a == c and len(b) >= 6 and not set(a) & set(b), (a, b, c))
        day(0)
        ck('묶음마다 카드가 있는 유형만', {g: sorted({y['ty'] for y in nw(JD, g)['st'][0]['it']}) for g in 'cfgd'} == {'c': ['R03', 'R05', 'R06', 'R07', 'R18'], 'f': ['R15', 'R16', 'R17'], 'g': ['R11', 'R12'], 'd': ['R09']})
        ck('종이가 받는 꼴 = lec_omr_sheet 의 문항', set(it[0]) == set(f('lec_omr_sheet', {'p_id': O3, 'p_sids': [HN], 'p_kind': 'err'})['items'][0]['it'][0]))
        # 틀린 어휘 세트
        n0, s0 = w.evaluate('() => LecMock.db().set.length'), t(BD, 'lec_set_home')
        r = f('lec_omr_vset', {'p_sid': HN})
        z = w.evaluate('(i) => LecMock.db().set.filter(function (x) { return x.id === i; })[0]', r['id'])
        ck('틀린 어휘 34개 = 그 학생에게만 보이는 세트', (r['n'], r['title']) == (34, '틀린 어휘 34개') and (z['kind'], z['class_ids'], z['sids'], z['box_id'], z['n'], z['ans_t'], z['posted_on'], z['hidden']) == ('voc', [], [HN], None, 34, 2, '2026-12-29', False) and [y['w'] for y in z['items']] == [y[0] for y in x['vo']] and all(y['ex'] and y['m'] and y['k'] for y in z['items']), z['items'][:1])
        h = t(HN, 'lec_set_home')
        ck('  학생 첫 화면에 나옴 · 다른 학생에게는 안 보임', '틀린 어휘 34개' in json.dumps(h, ensure_ascii=False) and t(BD, 'lec_set_home') == s0 and '틀린 어휘' not in json.dumps(t(GN, 'lec_set_home'), ensure_ascii=False), h)
        ck('  세트가 보통 세트처럼 열림 · 남은 못 엶', t(HN, 'lec_set_items', p_set=r['id']).get('ok') is True and t(BD, 'lec_set_items', p_set=r['id']).get('ok') is False, t(HN, 'lec_set_items', p_set=r['id']))
        g = [f('lec_set_get', {'p_set': r['id']}), f('lec_set_list_staff'), f('lec_set_staff', {'p_set': r['id']})]
        ck('  선생님의 세트 보기 · 목록 · 결과가 열림', all(y.get('ok') is True for y in g) and '틀린 어휘 34개' in json.dumps(g[1], ensure_ascii=False), [str(y)[:160] for y in g])
        ck('  만든 뒤 어휘는 빔 · 또 만들기 = none · 다른 칸은 그대로', su(HN)['vo'] == [] and f('lec_omr_vset', {'p_sid': HN}) == {'ok': False, 'err': 'none'} and CS(su(HN)) == CS(x) and w.evaluate('() => LecMock.db().set.length') == n0 + 1)
        t(HN, 'lec_omr_save', p_id=O1, p_d={'start': 1}); t(HN, 'lec_omr_save', p_id=O1, p_d={'end': 1})
        t(HN, 'lec_omr_save', p_id=O1, p_d={'fix': {'20': {'p': 5, 'e': 1, 'v': [0, 1, 1]}, '29': {'p': 4, 'v': [0, 0]}, '30': {'p': 3, 'e': 1, 'v': [1, 1, 0]}}})
        y = su(HN)
        ck('  다른 문항에서 또 틀리면 다시 들어옴 · 어법은 빼고 · 틀린 낱말이 든 문장은 예문으로 안 씀', [(z[0], bool(z[2])) for z in y['vo']] == [('absorb', True), ('attention', False)] and y['n'] == 7 and y['it'] == 315 and y['list'][0]['id'] == O1, y['vo'])
        w.evaluate('(i) => { var d = LecMock.db(); d.set = d.set.filter(function (x) { return x.id !== i; }); LecMock.save(d); }', r['id'])
        y = [z[0] for z in su(HN)['vo']]
        ck('  세트를 지우면 낱말이 돌아옴(같은 낱말은 한 번 · 새것부터)', len(y) == 35 == len(set(y)) and y[:2] == ['absorb', 'attention'], y)
        ck('어휘가 없는 학생 = none', f('lec_omr_vset', {'p_sid': GN}) == {'ok': False, 'err': 'none'} == f('lec_omr_vset', {'p_sid': 'zz'}))
        # 다른 선생님 · 로그인 안 함
        w.evaluate("() => LecMock.staff.setMe({ name: 'Joey', admin: false })")
        y = su(JD)
        ck('다른 선생님: 자기 반 학생은 보임 · 세트는 원장님만', y['ok'] and y['vs'] is False and y['n'] == 4 and er(f('lec_omr_vset', {'p_sid': JD})) == 'forbidden' and nw(JD, 'i')['ok'] and [er(q) for q in (su(GW), nw(GW, 'i'), f('lec_omr_vset', {'p_sid': GW}))] == ['forbidden'] * 3, y.get('vs'))
        w.evaluate('() => LecMock.staff.setMe(null)')
        ck('선생님이 아님(새 함수)', [er(q) for q in (su(HN), nw(HN, 'i'), f('lec_omr_vset', {'p_sid': HN}))] == ['forbidden'] * 3)
        w.evaluate("() => { var d = LecMock.db(); delete d.om.made; LecMock.save(d); }"); w.reload()
        ck('앞 판이 남긴 연습 자료는 새로 채움', w.evaluate("() => { LecMock.staff.setMe({ name: 'Benjamin', admin: true }); return T.s('lec_omr_stu', { p_sid: 's1001|김하늘' }); }")['n'] == 6)
        ck('화면 오류 없음(학생 한 명)', not w.bad, w.bad)

        # ---------------------------------------------------------------- ?omr 없음
        FN = """([s]) => { var o = ['lec_home', 'lec_more', 'lec_set_home', 'lec_set_home_v2', 'lec_family'].map(function (n) { try { return LecMock.rpc(n, { p_key: T.key(s) }); } catch (e) { return e.status; } });
          return JSON.stringify([o, Object.keys(LecMock.db()), LecMock.db().li, LecMock.see(s, 'lec_omr_open', {}), Object.keys(LecMock)]); }"""
        for q0 in ('', '&lis=1', '&omr=0'):
            z = page(br, q0)
            x = z.evaluate("([i, s]) => window.Lec.omrOpen(T.key(s), i).then(function (r) { return [r, LecMock.rpc('lec_more', { p_key: T.key(s) }), LecMock.db().om === undefined, !!LecMock.omr]; })", [O1, HN])
            ck('?omr 없음 = 404 · 새 칸 없음 «%s»' % q0, x[0] == {'ok': False, 'err': 'old'} and sorted(x[1]) == ['doc', 'lis', 'ok', 'today'] and x[2] and not x[3] and 'class-mock-omr.js' not in z.got and z.evaluate("() => T.s('lec_omr_box')") == {'http': 404}, x)
            if OLD:
                y = page(br, q0, OLD)
                for sid in (HN, BD, GW):
                    a, b = y.evaluate(FN, [sid]), z.evaluate(FN, [sid])
                    ck('옛 답과 글자까지 같음 «%s» %s' % (q0, sid[:5]), a == b, (len(a), len(b)))
        p.goto('http://om.test/p.html?demo=1')
        ck('?omr 를 빼고 다시 열면 자료를 걷어 냄', p.evaluate("(s) => { try { LecMock.rpc('lec_more', { p_key: 'tk-' + s }); } catch (e) { return String(e); } return LecMock.db().om === undefined; }", HN) is True)
        br.close()
    print('맞음 %d / %d' % (sum(RES), len(RES)))
    sys.exit(0 if all(RES) else 1)


main()
