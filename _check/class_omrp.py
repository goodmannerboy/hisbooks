# -*- coding: utf-8 -*-
# class-omr-p.js(확인 시험지 · 오답 시험지 · 새 지문 시험지 · 정답 쪽) 시험 — Playwright · Chromium · PDF 로 뽑아 기계로 봄
# 실행: python _check/class_omrp.py [이름의 한 부분 …]     HIS_CLASS_OUT = PDF 와 그림을 둘 폴더 · HIS_OMRP_SHOT=1 이면 쪽마다 그림도
# 지문 · 보기 · 어휘 · 이름은 모두 지어낸 것(실제 시험 글 없음)
import http.server, json, os, re, sys, tempfile, threading
import fitz
from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
OUT = os.environ.get('HIS_CLASS_OUT') or os.path.join(tempfile.gettempdir(), 'his_class_check')
os.makedirs(OUT, exist_ok=True)
SHOT = os.environ.get('HIS_OMRP_SHOT')
ONLY = sys.argv[1:]
OK = BAD = 0
NOW = ''


def ck(name, cond, detail=''):
    global OK, BAD
    if cond:
        OK += 1
    else:
        BAD += 1
        print('  틀림 [%s] %s :: %s' % (NOW, name, str(detail)[:400]))


# ── 지어낸 글 ──
T1 = ['Most of us believe that a clean desk is the sign of a clear mind.', 'Schools teach children to put every pencil back in its place, and offices hand out rules about what may stay on a table overnight.',
      'Yet a small test at a town library told a different story.', 'Forty visitors were asked to think of new uses for an empty glass jar, half of them at a bare table and half at a table covered with maps, string and old postcards.',
      'Those at the crowded table came up with almost twice as many ideas, and their ideas were also stranger.', 'One woman looked at a postcard of a lighthouse and turned the jar into a lamp for boats.',
      'Nobody at the bare table thought of light at all.', 'A little disorder, it seems, gives the mind more places to start from.', 'So before you clear everything away, ask whether today is a day for finishing work or a day for finding it.']
T2 = ['When a river town builds its first bridge, people usually talk about the time they will save.', 'What they rarely notice is how the bridge changes the people they meet.',
      'Before the bridge, a baker on the east bank knew perhaps two hundred customers by name.', 'Within a year of its opening, strangers were walking in every hour, and the baker had to learn a new way of talking.',
      'He began to explain his bread instead of simply handing it over.', 'In doing so he discovered what was special about it, something his old customers had never needed to hear.',
      'New roads do not only move our feet; they force us to put into words what we had long taken for granted.', 'That is why contact with outsiders so often makes a place more aware of itself, not less.']
T3 = ['Runners who train alone often stop at the first sign of pain.', 'Runners who train in pairs tend to go on a little longer, even when nobody says a word.',
      'It would be easy to call this pride, but the pairs in one mountain village gave another reason.', 'They said that hearing a second set of footsteps made the hill feel shorter.',
      'Our sense of effort, in other words, is not a simple report from the legs.', 'It is a guess the brain makes, and the brain counts company as a kind of strength.',
      'This does not mean that a partner can carry us up a mountain.', 'It means that the limit we feel is set earlier than the limit we have.', 'A friend beside us simply moves the first one closer to the second.']
T4 = ['Mina had carried the letter in her coat for eleven days.', 'Every evening she walked past the post box, touched the envelope and went home with it still in her pocket.',
      'On the twelfth day the wind was so strong that the coat blew open, and the letter flew across the square.', 'An old man caught it with his hat.',
      'He read the address, smiled and dropped it into the box before she could say a word.', 'For a moment Mina could not breathe.', 'Then she began to laugh, and she laughed all the way home.']
OX = ['the value of keeping a tidy place to work', 'how a little disorder can lead to new ideas', 'why libraries should lend out empty jars', 'the best way to remember where things are', 'dangers of working at a table for too long']
KX = ['정돈된 책상은 일의 효율을 높인다.', '새로운 길은 스스로를 돌아보게 한다.', '손님의 이름을 외우는 것이 장사의 기본이다.', '다리를 놓기 전에 주민의 뜻을 물어야 한다.', '낯선 사람과는 말을 아끼는 편이 낫다.']
VO = [['disorder', '어수선함', '명령', '질병'], ['bare', '텅 빈', '무거운', '드문'], ['strange', '낯선', '튼튼한', '곧은'], ['aware', '알고 있는', '두려운', '지친'], ['grant', '인정하다', '자라다', '미루다'],
      ['effort', '노력', '영향', '결과'], ['limit', '한계', '목표', '관계'], ['company', '함께 있음', '경쟁', '비교'], ['envelope', '봉투', '발전', '환경'], ['address', '주소', '드레스', '더하기'],
      ['force', '어쩔 수 없이 하게 하다', '용서하다', '잊어버리다'], ['notice', '알아차리다', '거절하다', '나누다'], ['overnight', '밤사이에', '바다 건너', '머리 위로'], ['string', '끈', '봄', '힘'], ['discover', '알아내다', '덮다', '되찾다'],
      ['simply', '그저', '비슷하게', '갑자기'], ['bank', '강둑', '의자', '뒤쪽'], ['crowded', '물건이 가득한', '왕관을 쓴', '흐린'], ['outsider', '바깥사람', '안내자', '주인'], ['guess', '짐작', '손님', '유리']]


def at(s, n, w):
    i = s[n].index(w)
    return [n, i, i + len(w)]


# 근거까지 쓰는 아홉 유형 · 으뜸 문장의 보기 답(w)과 강한 다른 문장의 보기 답(kw)
GEU = ('R03', 'R04', 'R05', 'R06', 'R07', 'R13', 'R14', 'R18', 'R19')
GW = [{4: '물건 많은 자리에서 생각이 두 배 나온 결과를 보임', 5: '엽서 한 장에서 새 쓰임이 나온 보기를 듦', 7: '어수선함이 생각을 시작할 곳을 늘린다고 정리함'},
      {4: '건네기만 하던 빵을 말로 풀기 시작한 장면임', 5: '설명하다가 빵의 남다른 점을 알게 되었다고 밝힘', 6: '길이 당연하던 것을 말로 옮기게 한다고 넓혀 말함', 7: '밖과 만날수록 스스로를 더 알게 된다고 정리함'},
      {4: '힘듦은 다리가 알리는 그대로가 아니라고 밝힘', 5: '힘듦은 뇌의 짐작이고 곁의 사람도 셈에 든다고 풀어 말함', 7: '느끼는 한계가 실제 한계보다 먼저 온다고 정리함'}]
NEWG = {'i': ('빈칸 · 함축 의미', ['R04', 'R13', 'R14']), 'f': ('순서 · 문장 넣기', ['R16', 'R17', 'R15']), 'g': ('어법 · 어휘', ['R11', 'R12']), 'c': ('주제 · 제목 · 요지', ['R03', 'R05', 'R06', 'R07', 'R18']), 'd': ('내용 일치 · 도표', ['R08', 'R09', 'R10'])}


def geu(x):
    q = x.get('q') or {}
    return x.get('ty') in GEU and bool(q.get('w')) and bool(q.get('k')) and bool(q.get('s'))


def card(ty, t=0):
    A = [T1, T2, T3][t % 3]
    c = {'s': list(A), 'st': '다음 글의 주제로 가장 적절한 것은?', 'o': list(OX), 'k': [7, 4] if A is T1 else [6, 7] if A is T2 else [4, 7], 'w': '글 전체를 묶는 문장', 'v': [], 'e': '글 전체를 묶는 문장이 답을 정해 줌', 'fn': ['postcard: 그림엽서']}
    if ty in ('R01', 'R03', 'R05'):
        c['st'] = '다음 글의 요지로 가장 적절한 것은?'; c['o'] = list(KX)
    elif ty in ('R07', 'R19'):
        c['st'] = '다음 글의 제목으로 가장 적절한 것은?'
    elif ty == 'R02':
        c.update(s=list(T4), st='다음 글에 드러난 Mina의 심경 변화로 가장 적절한 것은?', o=['nervous → relieved', 'angry → bored', 'proud → ashamed', 'calm → jealous', 'happy → lonely'], k=[6, 5], e='편지가 부쳐진 뒤 웃음을 터뜨림', fn=[])
    elif ty == 'R04':
        c['ul'] = at(c['s'], len(A) - 1, {id(T1): 'a day for finding it', id(T2): 'more aware of itself', id(T3): 'moves the first one closer'}[id(A)]); c['st'] = '밑줄 친 부분이 다음 글에서 의미하는 바로 가장 적절한 것은?'
    elif ty in ('R13', 'R14'):
        n = 7 if A is T1 else 6 if A is T2 else 7
        w = {id(T1): 'more places to start from', id(T2): 'put into words', id(T3): 'set earlier'}[id(A)]
        c['s'][n] = c['s'][n].replace(w, '____'); c['b'] = n; c['k'] = [4, 5]; c['st'] = '다음 빈칸에 들어갈 말로 가장 적절한 것은?'
        c['o'] = [w, 'less time', 'harder rules', 'fewer friends', 'an old habit'] if ty == 'R13' else [w + ' than we could ever have hoped for'] + OX[1:]
    elif ty in ('R11', 'R12', 'R20'):
        ws = {id(T1): ['is', 'put', 'were asked', 'covered', 'whether'], id(T2): ['they', 'changes', 'walking', 'handing', 'what was'], id(T3): ['who', 'even', 'hearing', 'is not', 'closer']}[id(A)]
        m, p = [], 0
        for w in ws:
            for n in range(p, len(A)):
                if w in A[n]:
                    m.append(at(A, n, w)); p = n + (1 if ws.index(w) else 0); break
        c['m'] = m; c['o'] = []; c['st'] = '다음 글의 밑줄 친 부분 중, %s 틀린 것은?' % ('어법상' if ty == 'R11' else '문맥상 낱말의 쓰임이') if ty != 'R20' else '밑줄 친 (a) ~ (e) 중에서 문맥상 낱말의 쓰임이 적절하지 않은 것은?'; c['e'] = '뒤의 말과 뜻이 어긋남'
        if ty == 'R11':
            c['f'] = {'r': 'covering', 'x': ['cover', 'to cover'], 'p': '앞의 말이 하는 쪽이라 -ing 꼴', 'y': ['a', 'b']}; del c['k']
    elif ty == 'R15':
        c['s'] = A[:4] + ['Glass was first made from sand many thousands of years ago.'] + A[4:]; c['n5'] = [2, 3, 4, 5, 6]; c['o'] = []; c['st'] = '다음 글에서 전체 흐름과 관계 없는 문장은?'; c['k'] = [8, 5]
    elif ty in ('R16', 'R21'):
        c.update(gv=A[:2], s=A[2:8], blk={'A': [0, 1], 'B': [2, 3], 'C': [4, 5]}, o=['(A)-(C)-(B)', '(B)-(A)-(C)', '(B)-(C)-(A)', '(C)-(A)-(B)', '(C)-(B)-(A)'], b1='B', cl={'A': [0, 6], 'B': [0, 5]}, st='주어진 글 다음에 이어질 글의 순서로 가장 적절한 것은?', e='(B)의 첫 말이 주어진 글을 바로 받음')
        del c['k']
    elif ty == 'R17':
        c.update(gv=[A[4]], s=A[:4] + A[5:], pos=[0, 1, 2, 3, 5], o=[], cw=[[0, 5]], st='글의 흐름으로 보아, 주어진 문장이 들어가기에 가장 적절한 곳은?'); del c['k']
    elif ty == 'R18':
        c.update(sum='A certain amount of ____(A) around us can help us ____(B) ideas we would not otherwise have.', o=['disorder …… find', 'silence …… hide', 'light …… sell', 'company …… forget', 'order …… repeat'], st='다음 글의 내용을 한 문장으로 요약하고자 한다. 빈칸 (A), (B)에 들어갈 말로 가장 적절한 것은?')
    elif ty == 'R24':
        c['s'][2] = '____(A), ' + c['s'][2]; c['s'][5] = '____(B), ' + c['s'][5]; c['b'] = [2, 5]; c['o'] = ['However …… For example', 'Therefore …… Instead', 'Besides …… However', 'Similarly …… Thus', 'Otherwise …… In short']; c['st'] = '빈칸 (A), (B)에 들어갈 말로 가장 적절한 것은?'
    elif ty == 'R22':
        c.update(s=list(T4), m=[at(T4, 0, 'her'), at(T4, 1, 'she'), at(T4, 4, 'He'), at(T4, 5, 'Mina'), at(T4, 6, 'she')], o=[], st='밑줄 친 부분 중, 가리키는 대상이 나머지 넷과 다른 것은?', k=[], e='세 번째만 노인을 가리킴', fn=[])
    if ty in GEU:   # 셋째마다: 강한 문장 하나 더 / 강한 하나와 약한 하나 / 약한 하나
        c['w'] = GW[t % 3][c['k'][0]]
        if t % 3 == 1: c['k'] = c['k'] + [3]
        if t % 3 < 2: c['kw'] = [GW[t % 3][c['k'][1]]]
    return c


ALL = ['R%02d' % i for i in range(1, 25)]
NM = ['김하늘', '이바다', '최새봄', '박구름', '정단비']


def it(ty, i, no=None, t=0, q=1, src=None):
    no = no or 18 + i % 28
    return {'ty': ty, 'src': src if src is not None else '%d년 %d월 고1 %d번' % (2020 + i % 5, [3, 6, 9, 11][i % 4], no), 'no': no, 'f': 18 + i % 28, 'a': [i * 7 % 5 + 1], 'q': card(ty, t) if isinstance(q, int) else q}


def stu(i, its, rest=(), vo=0, name=None):
    return {'sid': 's%d' % i, 'name': name or NM[i % 5] + ('' if i < 5 else str(i // 5 + 1)), 'cls': '고1 %s반' % 'AB'[i % 2], 'it': its, 'rest': list(rest), 'vo': [VO[(i + j) % 20] for j in range(vo)]}


def sheet(kind, items, title='2024년 3월 고1 모의고사'):
    return {'ok': True, 'title': title, 'kind': kind, 'items': items}


LONG = card('R19', 0); LONG['s'] = (T1 + T2 + T3) * 2; LONG['k'] = [7]
HUGE = card('R19', 1); HUGE['s'] = (T1 + T2 + T3 + T4) * 9; HUGE['k'] = [7]; HUGE['v'] = []
ONEW = card('R06', 0); ONEW['s'] = ['a' * 1500, 'b ' * 900 + 'end.', '짧은 문장.']; ONEW['k'] = [0]
EVIL = card('R06', 1); EVIL['s'] = ['<script>window.__x=1</script> A <b>bold</b> & "quoted" line comes first.'] + T2[1:]; EVIL['o'] = ['<img src=x onerror="window.__x=1">'] + OX[1:]; EVIL['st'] = '<i>물음</i> & 말'; EVIL['k'] = [0]; EVIL['e'] = '<u>해설</u>'
BROKEN = [None, {}, {'s': []}, {'s': ['One line only.']}, {'s': ['A gap ____ here.'], 'b': None, 'o': ['x', None, 'z'], 'k': [9]}, {'s': None, 'o': 5, 'k': 'x'}, {'s': ['Here is text.'], 'm': [[7, 0, 3], None, [0, 5, 2]], 'gv': None, 'blk': {'A': [0, 5]}, 'cl': {'A': None}, 'fn': None},
          {'s': ['One.', 'Two.'], 'cw': [None, [0, 3]], 'gv': ['Given.'], 'pos': [9, None], 'f': 3, 'v': 7}]

CASES = {
    '확인_유형 스물넷': (sheet('chk', [stu(0, [it(ty, i, t=i) for i, ty in enumerate(ALL)], [3, 14, 20, 21, 22], 20)]), 0),
    '확인_학생 아홉': (sheet('chk', [stu(j, [it(['R13', 'R07', 'R16', 'R11', 'R17', 'R05', 'R12', 'R14', 'R18', 'R15'][(i + j) % 10], i * 3 + j, no=18 + (i * 5 + j * 3) % 24, t=i + j) for i in range(2 + j)], [1, 2, 5] if j % 2 else [], [0, 1, 6, 12, 20, 3, 0, 9, 15][j]) for j in range(9)]), 0),
    '오답_학생 아홉 겹침': (sheet('err', [stu(j, [it(ty, n, no=n, t=n, src='2024년 3월 고1 %d번' % n) for n, ty in ((23, 'R06'), (29, 'R11'), (31, 'R13'), (33, 'R14'), (36, 'R16'), (38, 'R17'), (40, 'R18')) if (n + j) % 4], [5, 9, 11, 12, 13] if j % 3 else [], 0) for j in range(9)]), 0),
    '확인_겹치는 문항과 어휘': (sheet('chk', [stu(j, [it(ty, n, no=30 + n, t=n) for n, ty in enumerate(['R17', 'R13', 'R16', 'R24']) if n != j], [4] if j else [], 8) for j in range(4)]), 0),
    '확인_학생 하나 짧음': (sheet('chk', [stu(1, [it('R13', 1)], [], 1)]), 0),
    '확인_어휘만': (sheet('chk', [stu(2, [], [], 20)]), 0),
    '오답_번호만': (sheet('err', [stu(3, [], [1, 2, 3, 7, 30, 31])]), 0),
    '확인_아주 긴 글': (sheet('chk', [stu(0, [it('R13', 1), it('R19', 2, no=41, q=LONG), it('R06', 3, t=2), it('R19', 4, no=41, q=HUGE), it('R05', 5)], [4], 6)]), 2),
    '확인_띄어쓰기 없는 글': (sheet('chk', [stu(4, [it('R06', 1, q=ONEW), it('R07', 2)], [], 2)]), 1),
    '확인_빠진 칸': (sheet('chk', [stu(0, [it(['R13', '', 'R99', 'R06', 'R13', 'R08', 'R11', 'R17'][i], i, q=q) for i, q in enumerate(BROKEN)] + [None, {}, {'ty': 'R16'}], [2], 2), {}, None, {'name': '이바다', 'it': None, 'rest': None, 'vo': [['x'], None, ['late', '늦은', '늦은', None]]}]), 0),
    '확인_꺾쇠': (sheet('chk', [stu(1, [it('R06', 1, q=EVIL)], [], 0, name='<b>김하늘</b>')], title='<img src=x onerror="window.__x=1"> 과제 & "이름"'), 0),
    '확인_긴 이름': (sheet('chk', [stu(1, [it('R06', i, t=i) for i in range(4)], [], 3, name='알렉산드라 김하늘 이바다 최새봄')], title='아주 긴 과제 이름을 가진 겨울 방학 독해 특강 문제집 열두 번째 묶음 18~45번 다시 풀기 모음'), 0),
}
for g, (nm, tys) in NEWG.items():
    CASES['새 지문_' + g] = (dict(sheet('new', [stu(j, [it(tys[(i + j) % len(tys)], i * 2 + j, t=i + j) for i in range(10 - 2 * j)]) for j in range(3 if g == 'i' else 1)], ''), g=g), 0)
SIDE = 5.08 / 25.4 * 72


def norm(t):
    return re.sub(r'[\s\u00a0_]+', '', t)


def look(name, data, splits, pop, res):
    pdf = os.path.join(OUT, 'P_%s.pdf' % name)
    pop.pdf(path=pdf, prefer_css_page_size=True, print_background=True)
    d = fitz.open(pdf)
    sts = [s for s in data['items'] if isinstance(s, dict) and any(isinstance(s.get(k), list) and s[k] for k in ('it', 'rest', 'vo'))]
    dom = pop.evaluate('''() => [].map.call(document.querySelectorAll('.pg'), p => ({k: p.dataset.k, n: +p.dataset.n,
        q: p.querySelectorAll('.hd').length, frag: [].filter.call(p.querySelectorAll('.co .q'), e => !e.querySelector('.hd') && !/rs|vh|vo/.test(e.className)).length, nos: [].map.call(p.querySelectorAll('.hd b'), b => b.textContent),
        ends: [].map.call(p.querySelectorAll('.co'), c => { var a = c.getBoundingClientRect(), b = p.getBoundingClientRect(); return (a.bottom - b.top) * .75; }),
        wide: [].filter.call(p.querySelectorAll('.co *'), e => { var c = e.closest('.co').getBoundingClientRect(), r = e.getBoundingClientRect(); return r.right > c.right + 1 || r.left < c.left - 1; }).length }))''')
    ck('쪽 수 = 답의 쪽 수', len(d) == len(dom) == res['pages'], (len(d), len(dom), res))
    ck('A4', all(abs(p.rect.width - 595.28) < 1 and abs(p.rect.height - 841.89) < 1 for p in d), [p.rect for p in d][:2])
    ck('학생마다 새 쪽', sum(1 for x in dom if x['k'] == 's' and x['n'] == 1) == len(sts) == res['n'], (len(sts), res))
    ck('정답 쪽이 맨 뒤', dom[-1]['k'] == 'a' and [x['k'] for x in dom] == sorted([x['k'] for x in dom], reverse=True))
    ck('단 밖으로 나간 것 없음', not any(x['wide'] for x in dom), [x['wide'] for x in dom])
    ck('단이 바닥글에 안 닿음', all(e <= 806 for x in dom for e in x['ends']), [x['ends'] for x in dom])
    ck('갈린 문항 없음(한 단을 넘는 글만 이어짐)', (sum(x['frag'] for x in dom) > 0) == bool(splits), [x['frag'] for x in dom])
    text, over, out, empty = [], [], [], []
    for i, p in enumerate(d):
        ws = p.get_text('words')
        text.append(p.get_text())
        if len([w for w in ws if 76 < w[1] < 805]) < 3 and not (dom[i]['n'] > 1 and len(ws) > 8):
            empty.append(i + 1)
        for w in ws:
            if w[0] < SIDE or w[1] < SIDE or w[2] > 595.28 - SIDE or w[3] > 841.89 - SIDE:
                out.append((i + 1, w[4]))
        ch = [(c['bbox'], c['c'], s['size']) for b in p.get_text('rawdict')['blocks'] if b['type'] == 0 for l in b['lines'] for s in l['spans'] for c in s['chars'] if c['c'].strip()]
        # 글자 알맹이(위아래 28%씩 뺀 자리)끼리 겹치는지
        grid = {}
        for bb, c, z in ch:
            m = (bb[1] + bb[3]) / 2
            a = (bb[0] + (bb[2] - bb[0]) * .2, m - z * .22, bb[2] - (bb[2] - bb[0]) * .2, m + z * .22)
            ks = {(int(x // 12), int(y // 12)) for x in (a[0], a[2]) for y in (a[1], a[3])}
            for k in ks:
                for o, oc in grid.get(k, []):
                    if a[0] < o[2] and o[0] < a[2] and a[1] < o[3] and o[1] < a[3]:
                        over.append((i + 1, oc + c, [round(v) for v in a]))
            for k in ks:
                grid.setdefault(k, []).append((a, c))
        for im in p.get_drawings():
            r = im['rect']
            if r.width and (r.x0 < SIDE - 1 or r.x1 > 596 - SIDE or r.y1 > 842 - SIDE) and not (r.width > 590):
                out.append((i + 1, '선', [round(v) for v in r]))
        cols = {(im.get('color') or (0, 0, 0)) for im in p.get_drawings()}
        ck('검정 하나', all(max(c) < .02 or min(c) > .98 for c in cols), cols)
    # 머리 = class-paper.js 와 같은 값: 로고 없음 · 가는 줄 하나(70.1pt = 24.7mm, 굵기 .5) · 큰 숫자 = 문항 수
    for i, p in enumerate(d):
        first = i == 0 or dom[i]['k'] != dom[i - 1]['k'] or (dom[i]['k'] == 's' and dom[i]['n'] == 1)
        hl = [(round(g['rect'].y0, 1), round(g.get('width') or 0, 2)) for g in p.get_drawings() if g['rect'].width > 400 and g['rect'].height < 2 and g['rect'].y0 < 86]
        ck('그림(로고) 없음', not p.get_images())
        if first:
            ck('머리 줄 하나 24.7mm', len(hl) == 1 and abs(hl[0][0] - 70.1) < .6 and abs(hl[0][1] - .5) < .06, (i + 1, hl))
            top = min(c.y0 for c in [fitz.Rect(w[:4]) for w in p.get_text('words')] if c.y0 > 70)
            ck('머리 줄 아래 여백', top - 70.1 > 12, (i + 1, top))
    ck('여백 밖으로 나간 글자 없음', not out, out[:5])
    ck('겹친 글자 없음', not over, over[:6])
    ck('빈 쪽 없음', not empty, empty)
    al = '\n'.join(text)
    tt = norm(data['title'])
    ck('날짜 없음', not re.search(r'20\d\d\s*[.\-/]\s*\d|\d+월\s*\d+일|오늘|날짜', al), re.findall(r'20\d\d\s*[.\-/]\s*\d+|\d+월\s*\d+일|날짜', al))
    ck('빈 값이 글자로 안 나옴', not re.search(r'undefined|null|NaN|\[object', al))
    # 학생 쪽: 글이 빠짐없이 · 번호 차례
    err = data['kind'] == 'err'
    pi = -1
    grp = []
    for i, x in enumerate(dom):
        if x['k'] == 's':
            if x['n'] == 1:
                grp.append([])
            grp[-1].append(i)
    D = json.loads(pop.opener().evaluate('''(a) => JSON.stringify(a.map(t => ({ty: t, nm: LecOmrD.nm(t), w: LecOmrD.tx(t, 'w'), g: LecOmrD.tx(t, 'g'), k: LecOmrD.sn(t, 'k')})))''', sorted({str(x.get('ty') or '') for s in sts for x in (s.get('it') or []) if x})))
    W = {x['ty']: x for x in D}
    miss, tot = [], 0
    for s, g in zip(sts, grp):
        t = norm(''.join(text[i] for i in g))
        its = [x for x in (s.get('it') or []) if x is not None]
        nos = [n for i in g for n in dom[i]['nos']]
        ck('번호 차례', nos == [str(x['no']) if err else str(i + 1) for i, x in enumerate(its)], nos)
        ck('이름', norm(s.get('name') or '') in t)
        for x in its:
            q = x.get('q') or {}
            w = W[str(x.get('ty') or '')]
            g1 = w['g'] if geu(x) else w['w']
            if geu(x) and norm(g1) not in t: g1 = g1.replace('그렇게 판단한 근거', '그 근거')
            for v in [g1] + ([q['st'].replace('(a) ~ (e)', '①~⑤')] if q.get('st') else []):
                tot += 1
                if norm(v) not in t: miss.append(v)
            if q.get('s') and name != '확인_빠진 칸':
                for v in q['o'] + q['s'] + (q.get('gv') or []):
                    v = re.sub(r'____\([AB]\)', '____', v)
                    for part in [z for z in v.split('____')]:
                        # 밑줄 다섯의 ①~⑤ 는 문장 사이에 끼므로 빼고 견줌
                        tot += 1
                        if re.sub('[①②③④⑤]', '', norm(part)) not in re.sub('[①②③④⑤]|\\([AB]\\)', '', t) and re.sub(r'\([ABC]\)', '', norm(part)) not in re.sub(r'[①②③④⑤]|\([ABC]\)', '', t): miss.append(part)
        # 근거 줄 · 지시문 한 줄 · 42번 말: 문항마다(이어진 조각은 앞 문항에 붙여 봄)
        qs = pop.evaluate('''(g) => { var o = [], P = document.querySelectorAll('.pg'); g.forEach(i => [].forEach.call(P[i].querySelectorAll('.co .q'), e => {
            if (/rs|vh|vo/.test(e.className)) return; if (e.querySelector('.hd')) o.push([0, 0, '', '']); var c = o[o.length - 1], d = e.querySelector('.do');
            [].forEach.call(e.querySelectorAll('.wr'), w => { if (w.textContent === '근거') { c[0]++; c[1] = Math.max(c[1], w.querySelector('u').getBoundingClientRect().width * .75); } });
            if (d) c[2] = [d.textContent, d.getBoundingClientRect().height * .75]; c[3] += e.textContent; })); return o; }''', g)
        ck('근거 줄은 아홉 유형에만 하나씩', [q[0] for q in qs] == [int(geu(x)) for x in its], ([q[0] for q in qs], [x.get('ty') for x in its]))
        ck('근거 줄이 단 너비만큼', all(q[1] > 200 for q in qs if q[0]), [q[1] for q in qs])
        ck('근거 지시문은 아홉 유형에만 · 한 줄', all(('근거를 쓰시오' in q[2][0]) == geu(x) and (not geu(x) or q[2][1] < 13.5) for q, x in zip(qs, its) if q[2]), [q[2] for q in qs])
        ck('42번 말은 장문 제목에만', all(('42번의 틀린 어휘가 하나 들어 있음.' in q[3]) == (x.get('ty') == 'R19' and bool((x.get('q') or {}).get('s'))) for q, x in zip(qs, its)), [x.get('ty') for x in its])
        ck('«답» 칸 없음', not pop.evaluate("[].some.call(document.querySelectorAll('.wr span'), e => e.textContent === '답')"))
        # 어휘: 뜻 셋이 다 있고 자리는 정답 쪽과 같음(아래)
        ck('다시 풀 번호 줄', ('시험지에서다시풀번호' in t) == bool(s.get('rest')))
        ck('어휘 칸', ('알맞은뜻을고르시오' in t) == bool([v for v in (s.get('vo') or []) if v and len(v) > 1]))
        for i in g:
            ck('쪽마다 이름', norm(s.get('name') or '') in norm(text[i]))
    ck('지시문 · 물음말 · 지문 · 보기가 모두 찍힘(%d)' % tot, not miss, miss[:4])
    # 정답 쪽
    key = pop.evaluate('''() => { var o = [], c = null; function n(t) { return {t: t, an: [], va: []}; }
        function k(e) { c.va.push([e.querySelector('b').textContent, [].map.call(e.querySelectorAll('span'), s => s.textContent)]); }
        [].forEach.call(document.querySelectorAll('.pg[data-k=a] .co .f'), e => { var l = e.classList;
        if (l.contains('nm')) o.push(c = n(e.textContent));
        else if (l.contains('sn')) { o.push(c = n(e.querySelector('em').textContent)); [].forEach.call(e.querySelectorAll('.k'), k); }
        else if (l.contains('an')) c.an.push([(e.querySelector(':scope>b') || {}).textContent || '', e.querySelector('strong').textContent, e.querySelector('p.e u') ? e.querySelector('p.e u').textContent : '', (e.querySelector('p.w') || {}).textContent || '', [].map.call(e.querySelectorAll('p.e'), p => [(p.querySelector('small') || {}).textContent || '', (p.querySelector('u') || {}).textContent || '', p.nextElementSibling && p.nextElementSibling.className === 'g' ? p.nextElementSibling.textContent : '', p.getBoundingClientRect().height * .75]), e.querySelectorAll('p.g').length]);
        else if (l.contains('k')) k(e); }); return o; }''')
    C = '①②③④⑤'
    shared = any('문항마다' in x['t'] for x in key)
    for s, k in zip(sts, key):
        its = [x for x in (s.get('it') or []) if x is not None]
        want = [[str(x['no']) if err else str(i + 1), ''.join(C[a - 1] for a in x.get('a') or []) or '–'] for i, x in enumerate(its)]
        if shared:
            got = [v.split(' ') for h, vs in k['va'] if h == '정답' for v in vs]
        else:
            got = [x[:2] for x in k['an']]
        ck('정답 쪽의 이름', norm(s.get('name') or '') in norm(k['t']), k['t'])
        ck('정답 쪽의 번호와 답', got == want, (got[:4], want[:4]))
    rows = [x for k in key for x in k['an']]
    # 근거를 쓰는 유형의 정답: 으뜸 문장 + 보기 답, «이 문장도 맞음» + 강한 문장 + 보기 답, 약한 문장은 번호만
    src = {}
    for s, k in zip(sts, key):
        for x, a in zip([x for x in (s.get('it') or []) if x is not None], k['an']): src[id(a)] = x
    first = {}
    for s in sts:
        for x in (s.get('it') or []):
            if x: first.setdefault((x.get('src'), x.get('no')), x)
    seen = 0
    for n, a in enumerate(rows):
        x = src.get(id(a)) if not shared else list(first.values())[n] if len(first) == len(rows) else None
        if x is None: continue
        q = x.get('q') or {}
        if not geu(x):
            ck('다른 유형의 정답에는 보기 답 없음', a[5] == 0 and not any('이 문장도' in e[0] for e in a[4]), (x.get('ty'), a[4]))
            continue
        seen += 1
        k, kw = q['k'], q.get('kw') or []
        see, weak = k[:1 + len(kw)], sorted(i + 1 for i in k[1 + len(kw):])
        want = [('' if j == 0 else '이 문장도 맞음 · ') + (W[x['ty']]['k'] + ' · ' if j == 0 else '') + '%d번째 문장' % (i + 1) + ('(%s번째도 맞음)' % ' · '.join(map(str, weak)) if j == 0 and weak else '') for j, i in enumerate(see)]
        ck('정답지의 문장 이름', [e[0] for e in a[4]] == want, ([e[0] for e in a[4]], want))
        ck('정답지의 보기 답', [norm(e[2]) for e in a[4]] == [norm('보기 답' + v) for v in [q['w']] + kw][:len(see)] and a[5] == len(see), [e[2] for e in a[4]])
        for i, e in zip(see, a[4]):
            z, st = [norm(v) for v in e[1].split(' … ')], norm(q['s'][i])
            ck('정답지의 문장 = 그 번호의 문장 · 한 줄', st.startswith(z[0]) and st.endswith(z[-1]) and e[3] < 13.5, (e, q['s'][i][:80]))
    if shared:
        ck('겹치는 문항은 한 번만', len(rows) == len({(x['src'], x['no']) for s in sts for x in s['it']}), len(rows))
    allq = [norm(t) for s in sts for x in (s.get('it') or []) if x and x.get('q') for t in (x['q'].get('s') or [])]
    bad = []
    for x in rows:
        if x[2] and ' · ' not in x[2] and not x[2].startswith('('):
            a = [norm(z) for z in x[2].split(' … ')]
            if not any(t.startswith(a[0]) and t.endswith(a[-1]) or a[0] in t for t in allq + [norm(g) for s in sts for y in (s.get('it') or []) if y and y.get('q') for g in (y['q'].get('gv') or [])]): bad.append(x[2])
    ck('근거 문장이 글 그대로', not bad, bad[:2])
    if data['kind'] == 'new':
        ttl = NEWG[data['g']][0] + ' 새 지문'
        ck('새 지문 시험지의 제목', all(norm(ttl) in norm(text[i]) for i, x in enumerate(dom) if x['n'] == 1) and pop.title().startswith(ttl), pop.title())
        ck('새 지문 시험지: 이름 칸과 출처', all('이름' in text[g[0]] for g in grp) and all(norm(x['src']) in norm(''.join(text[i] for i in g)) for s, g in zip(sts, grp) for x in s['it']))
    # 어휘 답: 학생 쪽에서 그 자리의 뜻 = 정답 쪽의 뜻 = 자료의 바른 뜻
    vs = pop.evaluate('''() => { var o = [], c; [].forEach.call(document.querySelectorAll('.pg[data-k=s]'), p => { if (p.dataset.n === '1') { c = []; o.push(c); }
        [].forEach.call(p.querySelectorAll('.vo'), e => c.push([e.querySelector('em').textContent, [].map.call(e.querySelectorAll('i'), i => i.textContent)])); }); return o; }''')
    pos = []
    for s, v, k in zip(sts, vs, key):
        good = {x[0]: x for x in (s.get('vo') or []) if x and len(x) > 1}
        ans = [z for h, a in k['va'] if h == '어휘' for z in a]
        ck('어휘 수', len(v) == len(ans) == len(good), (len(v), len(ans), len(good)))
        for i, (w, o) in enumerate(v):
            m = re.match(r'(\d+) ([①②③]) (.*)', ans[i])
            ck('어휘 답', m and int(m[1]) == i + 1 and o[C.index(m[2])] == m[2] + ' ' + m[3] and m[3] == good[w][1] and sorted(x[2:] for x in o) == sorted({z for z in good[w][1:] if z}), (w, o, ans[i]))
            pos.append(C.index(m[2]) if m else -1)
    if len(pos) > 30:
        ck('어휘 답 자리가 고루', all(pos.count(i) > len(pos) * .18 for i in range(3)), [pos.count(i) for i in range(3)])
    nq = sum(len([x for x in (s.get('it') or []) if x]) for s in sts)
    np = sum(1 for x in dom if x['k'] == 's')
    print('%-16s 학생 %d · 문항 %d · 시험지 %d쪽(한 쪽 %.1f문항) · 정답 %d쪽 · 본문 %s' % (name, len(sts), nq, np, nq / np, len(dom) - np, sorted(set(pop.evaluate("()=>[].map.call(document.querySelectorAll('.q .od'),e=>e.style.getPropertyValue('--od-fs'))")))))
    if SHOT:
        for i, p in enumerate(d):
            if i < 14 or i >= len(d) - 3:
                p.get_pixmap(dpi=110).save(os.path.join(OUT, '%s_%02d.png' % (name, i + 1)))
    d.close()


def main():
    global NOW

    class Q(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *a, **k): super().__init__(*a, directory=REPO, **k)
        def log_message(self, *a): pass
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Q)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = 'http://127.0.0.1:%d/' % srv.server_address[1]
    with sync_playwright() as pw:
        b = pw.chromium.launch(args=['--proxy-server=http://127.0.0.1:9', '--proxy-bypass-list=127.0.0.1'])
        cx = b.new_context(viewport={'width': 1280, 'height': 900})
        cx.add_init_script('window.print = function () { window.__p = (window.__p || 0) + 1; };')
        errs, outside = [], []
        cx.on('request', lambda r: outside.append(r.url) if not r.url.startswith((base, 'blob:', 'data:', 'about:')) else None)
        pg = cx.new_page()
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.route('**/_omrp.html', lambda r: r.fulfill(content_type='text/html; charset=utf-8', body='<!doctype html><meta charset="utf-8"><title>시험</title><link rel="icon" href="data:,"><body><script src="class-omr-d.js"></script><script src="class-omr-p.js"></script>'))
        pg.goto(base + '_omrp.html')
        for name, (data, splits) in CASES.items():
            if ONLY and not any(o in name for o in ONLY): continue
            NOW = name
            with pg.expect_popup() as e:
                pg.evaluate('(d) => { window.__r = null; (d.kind === "new" ? LecOmrP.open({kind: "new", g: d.g, st: d.items}, {toast: function (t) { window.__t = t; }}) : LecOmrP.sheet(d, {toast: function (t) { window.__t = t; }})).then(function (r) { window.__r = r; }); }', data)
            pop = e.value
            pop.on('pageerror', lambda e: errs.append(str(e)))
            pg.wait_for_function('window.__r', timeout=90000)
            res = pg.evaluate('window.__r')
            ck('답 ok', res.get('ok'), (res, errs))
            if res.get('ok'):
                pop.wait_for_function('window.__p === 1', timeout=5000)
                ck('넣은 글이 돌지 않음', not pop.evaluate('window.__x') and not pop.evaluate("document.querySelectorAll('.pg script,.pg img').length"))
                look(name, data, splits, pop, res)
            pop.close()
        if not ONLY:
            NOW = '그 밖'
            with pg.expect_popup() as e:
                r = pg.evaluate("() => LecOmrP.sheet({ok: true, title: 'x', kind: 'chk', items: []}, {toast: function (t) { window.__t = t; }})")
            ck('뽑을 것이 없으면', r == {'ok': False, 'why': 'none'} and pg.evaluate('window.__t') == '뽑을 문항이 없어요.' and '뽑을 문항이 없어요.' in e.value.content(), r)
            e.value.close()
            with pg.expect_popup() as e:
                r = pg.evaluate("() => { window.__t = ''; return LecOmrP.open({kind: 'new', g: 'i', st: []}, {toast: function (t) { window.__t = t; }}); }")
            ck('새 지문이 없으면', r == {'ok': False, 'why': 'none'} and pg.evaluate('window.__t') == '뽑을 문항이 없어요.', r)
            e.value.close()
            with pg.expect_popup() as e:
                r = pg.evaluate("(d) => { var w = window.open('', '_blank'); return LecOmrP.open({kind: 'new', g: 'zz', st: d.items}, {win: w, print: false}).then(r => [r.ok, w.__p || 0, w.document.title, w.document.querySelectorAll('.pg').length === r.pages]); }", CASES['새 지문_g'][0])
            ck('모르는 묶음 글자면 «새 지문»만 · 미리 연 창', r[0] and r[1] == 0 and r[2].startswith('새 지문') and r[3], r)
            e.value.close()
            for bad in ('null', '{}', "{items: 3}", "'x'"):
                ck('엉뚱한 자료 ' + bad, pg.evaluate('() => LecOmrP.html(%s).then(r => r.pages)' % bad) == 0)
            r = pg.evaluate("(d) => { var o = window.open; window.open = function () { return null; }; return LecOmrP.sheet(d, {}).then(function (r) { window.open = o; return [r.ok, document.querySelectorAll('iframe').length, [].map.call(document.querySelectorAll('iframe'), f => f.contentWindow.__p || 0)]; }); }", CASES['확인_학생 하나 짧음'][0])
            ck('새 창이 막히면 숨은 틀에서 인쇄', r[0] and 1 in r[2], r)
            with pg.expect_popup() as e:
                r = pg.evaluate("(d) => { var w = window.open('', '_blank'); return new Promise(k => setTimeout(k, 300)).then(() => LecOmrP.sheet(d, {win: w, print: false})).then(r => [r, w.__p || 0, w.document.querySelectorAll('.pg').length]); }", CASES['확인_학생 하나 짧음'][0])
            ck('미리 연 창 · 인쇄 안 함', r[0]['ok'] and r[1] == 0 and r[2] == r[0]['pages'], r)
            e.value.close()
            s = CASES['확인_어휘만'][0]
            h = pg.evaluate("(d) => Promise.all([LecOmrP.html(d), 0]).then(a => LecOmrP.html(d).then(b => a[0].html === b.html))", s)
            ck('두 번 뽑아도 같은 종이', h)
            v = json.loads(json.dumps(s)); st = v['items'][0]
            st['vs'] = [[w[0], [w[2], w[1], w[3]]] for w in st['vo']]; st['va'] = [2] * len(st['vo'])
            h = pg.evaluate("(d) => LecOmrP.html(d).then(r => { var x = new DOMParser().parseFromString(r.html, 'text/html'); return [x.querySelector('.vo i').textContent, x.querySelectorAll('.va span').length, [].every.call(x.querySelectorAll('.va span'), s => / ② /.test(s.textContent))]; })", v)
            ck('서버가 정한 어휘 자리를 따름', h == ['① ' + st['vo'][0][2], 20, True], h)
        ck('오류 0', not errs, errs[:3])
        ck('바깥 요청 0', not outside, outside[:3])
        b.close()
    srv.shutdown()
    print('맞음 %d · 틀림 %d' % (OK, BAD))
    return 1 if BAD else 0


if __name__ == '__main__':
    sys.exit(main())
