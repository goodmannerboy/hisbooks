# -*- coding: utf-8 -*-
"""
레벨테스트 통지서 진단 검사 (his-lt306) — §8-306
------------------------------------------------
신규생 통지서와 능력시험 통지서의 «진단»이 틀린 문항과 맞는지, 앱에 든 함수를 그대로 꺼내 노드로 돌려 본다(몇 초 · 브라우저 안 엶).

    py _check/his-lt306.py
"""
import io, json, os, re, shutil, subprocess, sys, tempfile

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace', line_buffering=True)
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); R = []


def ck(name, cond, info=''):
    R.append(bool(cond)); print('  %s %s%s' % ('OK  ' if cond else '실패', name, '' if cond or info == '' else ' — ' + str(info)[:600]))


src = open(os.path.join(ROOT, 'index.html'), encoding='utf-8', newline='').read()
i = src.index('>', src.rindex('<script type="__bundler/template"')) + 1; T = json.JSONDecoder().raw_decode(src[i:].lstrip())[0]


def grab(name):
    """앱에 든 함수 하나를 글자 그대로"""
    i = re.search(r'(?<![\w.])' + name + r'\([^)]*\)\s*\{', T).start(); d = 0; k = T.index('{', i); q = None
    while True:
        c = T[k]
        if q:
            if c == '\\': k += 2; continue
            if c == q: q = None
        elif c in '\'"`': q = c
        elif c == '{': d += 1
        elif c == '}':
            d -= 1
            if d == 0: return T[i:k + 1]
        k += 1


print('=' * 60 + '\n 레벨테스트 통지서 진단 검사 (his-lt306 · §8-306)\n' + '=' * 60)
# 1. 글
P = [T[m.start():max(T.find('data-lt-grade', m.start()), m.start() + 400)] for m in re.finditer('<div data-notice-diag="1"', T)]
ck('진단 칸은 통지서 둘에 하나씩 · 흰 종이판', len(P) == 2 and all('background:#FFFEFA' in x[:260] for x in P), [len(P), [x[:160] for x in P]])
ck('흰 종이 위에 옛 크림 글자가 남지 않음', all(not re.search(r'color:#(F6E6BC|FFF8E4|F7EFD8|F1E8CF|FBF4E0)', x) for x in P))
ck('반 배정 까닭은 세 자리가 한 계산(_ltDownNote)', T.count('note = this._ltDownNote(rows[idx], pts.grammar, pts.read, d)') == 3 and T.count("note = ' 문법·독해 점수가") == 0)
ck('옛 «자동 문구 넣기» 단추 없음 · 적는 칸에 어디로 나가는지 적음', 'ltFillDiagnosis' not in T and T.count('여기에 직접 적은 말은 «선생님 한마디»로 따로 나갑니다') == 1)
if '_ltPlanBank() {' not in T: ck('틀린 문항으로 짜는 진단 함수가 있음', False); print(' 실패 — 새 진단이 없는 판'); sys.exit(1)
B = grab('_ltPlanBank'); ck('쓰지 않는 말(재시험 · 맞을 때까지 · 문법 용어 준동사)이 없음', not re.search('재시험|맞을 때까지|준동사', B))
# 2. 앱의 함수를 노드로
FN = ('_ltOmrKeys', '_welT', '_welN', 'studentTitle', '_ltCalc', '_ltAreaOf', '_ltAutoDiag', '_ltDiagMerge', 'ltInterpret', '_ltPlanBank', '_ltJosa', '_ltPlan', '_ltDownNote', '_ltNoteEnd', '_ltDiagSplit', '_ltRecLine')
JS = 'class A {\n' + '\n'.join(grab(n) for n in FN) + '\n}\n' + r'''
const a = new A(), bad = {}, S3 = ['초등', '중등', '고등'], KEYS = a._ltOmrKeys(), I = a._ltPlanBank().I; let n0 = 0, n1 = 0, sd = 7;
const no = (k, v) => { (bad[k] = bad[k] || []).push(v); }, rnd = () => (sd = (sd * 1103515245 + 12345) % 2147483648) / 2147483648;
S3.forEach((s) => { if (I[s].length !== 45 || I[s].some((x) => !/^[A-Z]\d?\|./.test(x))) no('문항 이름표가 45개가 아님', s); });
const run = (s, w) => { n0++; const hit = (n) => w.indexOf(n) < 0, r = a._ltPlan(s, hit, null, '김가온'), id = s + ' ' + w.join(','), K = KEYS[s], pt = (n) => K.p3.indexOf(n) >= 0 ? 3 : 2, tot = w.reduce((x, n) => x + pt(n), 0);
  if (!r.on) return no('진단이 비었음', id); if (/undefined|null|NaN|  /.test(JSON.stringify(r))) no('빈 값', id); if (r.rows.length < 1 || r.rows.length > 2) no('줄 수', id);
  const used = r.rows.map((x) => (x.nums.match(/\d+/g) || []).map(Number)); used.forEach((L) => L.forEach((q) => { if (w.indexOf(q) < 0) no('맞힌 문항을 틀렸다고 적음', id + ' ' + q); })); if (used.length === 2 && used[0].some((q) => used[1].indexOf(q) >= 0)) no('같은 문항이 두 줄에', id);
  r.rows.forEach((x) => { if (!x.t || !x.how) no('빈 줄', id); }); const m = /놓친 (\d+)점 중 (\d+)점/.exec(r.sum), m2 = /모두 (\d+)점/.exec(r.sum); if ((m && (+m[1] !== tot || +m[2] > tot)) || (m2 && +m2[1] !== tot)) no('점수 합', id + ' ' + r.sum);
  const an = {}; for (let n = 1; n <= 45; n++) an[n] = hit(n) ? K.key[n - 1] : 0; const c = a._ltCalc(s, an), t = a._ltRecLine(s, hit, '', '추천 반은 ' + c.level + '입니다.' + c.note); if (!t || /undefined/.test(t)) no('반 글', id); if (c.note.indexOf('아래 반') >= 0 && !/못 미쳤습니다/.test(t)) no('까닭 빠짐', id);
  if (w.length === 1 || !(n0 % 5)) { const auto = a._ltAutoDiag(s, an), old = auto.replace(/ [가-힣0-9· ]+가 위 반 기준에 못 미쳐/, ' 문법·독해 점수가 이 반 기준에 못 미쳐'); ['', ' 어휘를 먼저 외우면 좋겠습니다.', '\n소리 내어 읽어 오세요.'].forEach((me) => { n1++;
    if (a._ltDiagSplit(auto + me).me !== me.trim() || a._ltDiagSplit(old + me).me !== me.trim()) no('선생님 글이 자동 글과 섞임', id); if (a._ltDiagMerge(old + me, auto) !== auto + me || a._ltDiagMerge(auto + me, auto) !== auto + me) no('다시 채점하면 글이 겹침', id); if (a._ltDiagSplit(auto + me).rec !== '추천 반은 ' + c.level + '입니다.' + c.note) no('추천 반이 다름', id); }); } };
S3.forEach((s) => { run(s, []); for (let i = 1; i <= 45; i++) { run(s, [i]); for (let j = i + 1; j <= 45; j++) run(s, [i, j]); } for (let q = 0; q < 2000; q++) { const p = Math.pow(rnd(), 1.4), w = []; for (let n = 1; n <= 45; n++) if (rnd() < p) w.push(n); run(s, w); } });
for (let g = 1; g <= 9; g++) if (a._ltDiagSplit(a.ltInterpret(g)).me !== '' || a._ltDiagSplit(a.ltInterpret(g) + ' 화이팅').me !== '화이팅') no('옛 자동 문구가 선생님 글로 나감', g);
if (a._ltDiagSplit('추천 반은 M-M입니다. 단어부터 합시다.').me !== '추천 반은 M-M입니다. 단어부터 합시다.') no('직접 적은 글이 깎임', '');
console.log(JSON.stringify({ n0: n0, n1: n1, bad: Object.keys(bad).map((k) => [k, bad[k].length, bad[k].slice(0, 2)]) }));'''
try:
    import playwright
    NODE = os.path.join(os.path.dirname(playwright.__file__), 'driver', 'node.exe' if os.name == 'nt' else 'node')
except ImportError:
    NODE = shutil.which('node')
f = tempfile.NamedTemporaryFile('w', suffix='.cjs', delete=False, encoding='utf-8'); f.write(JS); f.close()
try:
    p = subprocess.run([NODE, f.name], capture_output=True, text=True, encoding='utf-8')
finally:
    os.unlink(f.name)
O = json.loads(p.stdout) if p.stdout.strip() else {'n0': 0, 'n1': 0, 'bad': [p.stderr[:500]]}
ck('무작위로 틀린 %d가지: 줄 · 문항 번호 · 점수 합 · 반 글이 답안과 맞음' % O['n0'], O['n0'] > 9000 and not O['bad'], O['bad'])
ck('자동 글과 선생님 글이 갈리고, 다시 채점해도 겹치지 않음(%d번)' % O['n1'], O['n1'] > 3000 and not O['bad'], O['bad'])
print('-' * 60 + '\n %s — %d개%s' % ('통과' if all(R) else '실패', len(R), '' if all(R) else ' 중 실패 %d개' % R.count(False)))
sys.exit(0 if all(R) else 1)
