# -*- coding: utf-8 -*-
"""
카드 3D 검사 (his-card3d) — §8-292
------------------------------------
보내는 그림 카드와 히즈클래스 일지의 3D 꾸밈이 제자리에 있는지 글과 파일만 본다(몇 초 · 브라우저 안 엶).

    py _check/his-card3d.py                     # 지금 폴더
    py _check/his-card3d.py --base 957be29      # 바탕(v33.432) 카드와 글자까지 견줌 — 허락하신 글자 말고 달라진 것이 있으면 걸림
"""
import difflib, io, json, os, re, subprocess, sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace', line_buffering=True)
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); R = []


def ck(name, cond, info=''):
    R.append(bool(cond)); print('  %s %s%s' % ('OK  ' if cond else '실패', name, '' if cond or info == '' else ' — ' + str(info)[:500]))


def tpl(s):
    ln = s.split('\n')[216]
    return json.JSONDecoder().raw_decode(ln[ln.index('>') + 1:])[0]


def cards(t):
    """그림으로 나가는 카드(data-cardfont) 틀을 짝 맞춰 떼어 냄 — {id: [글]}"""
    out = {}
    for m in re.finditer(r'<div id="([^"]+)"[^>]*data-cardfont="1"', t):
        d = 0
        for x in re.finditer(r'<div\b|</div>', t[m.start():]):
            d += 1 if x.group(0) != '</div>' else -1
            if d == 0:
                out.setdefault(m.group(1), []).append(t[m.start():m.start() + x.end()]); break
    return out


def words(h):
    """꾸밈을 뺀 글자(칸 나눔은 없앰) — 조건 · 되풀이 틀은 남김"""
    h = re.sub(r'<!--.*?-->', '', h, flags=re.S)
    h = re.sub(r'<(sc-if|sc-for)\b[^>]*>', lambda m: '⟦' + re.sub(r' hint-placeholder-\w+="[^"]*"', '', m.group(0)[1:-1]) + '⟧', h)
    return ' '.join(re.sub(r'<[^>]*>', ' ', h).split())


src = open(os.path.join(ROOT, 'index.html'), encoding='utf-8', newline='').read()
T = tpl(src); C = cards(T)
jr = open(os.path.join(ROOT, 'class-jr.js'), encoding='utf-8').read()
J4 = ['cap-{{ s.studentId }}', 'monthcap-{{ ms.sid }}', 'counselcap', 'profilecap']

print('=' * 60 + '\n 카드 3D 검사 (his-card3d · §8-292)\n' + '=' * 60)
# 1. 그림 파일
use = sorted(set(re.findall(r'assets/k3/[a-z0-9]+\.(?:webp|woff)', src + jr)) | {'assets/k3/t%02d.webp' % i for i in range(1, 16)})
miss = [u for u in use if not os.path.exists(os.path.join(ROOT, u))]
ck('쓰는 그림 · 글꼴 파일 %d개가 모두 있음' % len(use), len(use) >= 22 and not miss, miss)
# 2. 네 일지의 꾸밈 표시
for k in J4:
    h = C.get(k, [''])[0]
    n = {'글자': len(re.findall(r'data-k3="', h)), '판': len(re.findall(r'data-k3p="n"', h)), '로고': h.count('data-k3l="1"'), '맨 아래': h.count('data-k3foot="1"'), '숫자 폭': len(re.findall(r'data-pn(?:um)?="1"', h[:200]))}
    ck('%s: 머리 · 로고 · 한마디 · 맨 아래 한 줄' % k, n['글자'] >= 8 and n['판'] == 1 and n['로고'] == 1 and n['맨 아래'] == 1 and n['숫자 폭'] == 1 and 'SINCE 2014' in h, n)
ck('장학마일리지 칸 셋: 티어 그림 · 막대', all(C[k][0].count('data-k3t="1"') == 1 and C[k][0].count('class="k3g"') == 1 for k in (J4[0], J4[1], J4[3])))
ck('오늘 수업 내용 · 다음 수업 과제는 제목과 밑줄만', C[J4[0]][0].count('data-k3="t"') == 1 and C[J4[0]][0].count('data-k3="u"') == 1)
ck('네 일지에 캐릭터 없음(원장님 12-24)', not any(x in C[k][0] for k in J4 for x in ('his_fish', 'wel.webp')))
# 3. 그림으로 뽑을 때 깨지는 꼴
bad = [(k, p) for k, L in C.items() for h in L for p in (r'background-clip:\s*text', r'box-shadow:[^;"]*\binset\b', r'mask-image', r'border-image', r'object-fit') if re.search(p, h)]
ck('카드 틀에 그림 엔진이 못 그리는 꾸밈 0', not bad, bad)
ck('카드 글꼴 조각 둘 모두 «A · ₩»는 Pretendard 로', T.count('unicode-range: U+0-40, U+42-20A8, U+20AA-10FFFF;') == 2)
ck('실행 코드: _k3 는 _capFit 다음 _stripZeroSizeBg 안에서 · 미리보기는 그림 없이', 'if (!view) this._k3(root); }' in T and 'this._stripZeroSizeBg(clone, 1);' in T)
# 4. 등록 확정 창
ck('등록 확정 창은 하나 · <main> 밖', T.count('data-welw="1"') == 1 and T.index('data-welw="1" style') < T.index('<main class="scroll-y"'))
ck('창의 단추: 그림 복사 · 안내 글 복사 · 방금 등록 취소 · 닫기', all(x in T for x in ('welcome.onCopy', 'welcome.onText', 'welcome.onRevert', 'welcome.onClose')) and 'class.html?i=1' in T)
# 4-2. 그림을 못 받거나 한 번 실패했을 때
ck('한마디 판 넷에 딥그린 바탕색(일간 «복사»가 다시 찍을 때 배경 그림을 모두 지움) · 히즈클래스 셋도', all(re.search(r'data-k3p="n"[^>]*style="background:#0C4631 linear-gradient', C[k][0]) for k in J4) and jr.count('background:#0C4631 linear-gradient') >= 3)
ck('마일리지 안내: 왕좌 · 알약 · 금줄 · 금화마다 못 받았을 때의 모양', len(re.findall(r'<img src="assets/k3/(?:throne|gpill|gband|gcoin)\.webp" data-k3f="[^"|]*\|[^"|]+"', C['mileageguide-cap'][0])) == 4 and '%%' not in C['mileageguide-cap'][0] and "getAttribute('data-k3f')" in T and re.search(r"emblem-' \+ '161514131211100908070605040302'", T) is not None)
ck('3D 로고를 못 받으면 예전 로고 · 너비를 적어 두어 학원 이름과 겹치지 않음(글자 자리를 재는 때에 그림이 아직 없을 수 있음)', "['width:89px;height:45px;flex:none;', 'assets/his-logo.png']" in T and "'width:89px;height:45px;flex:none'; t.src = 'assets/his-logo.png'" in jr)
m1 = re.search(r'\.k3rs\{--e:1px;left:-4px;right:-4px;-webkit-mask-image:linear-gradient\(90deg,(.*?)\);\}', T); m2 = re.search(r"contains\('k3rs'\)\).*?\[(\[\.25, 0\].*?)\]\.forEach", T)
cssr = [(float(d), float(v)) for v, d in re.findall(r'rgba\(0,0,0,([\d.]+)\) calc\(var\(--e\)\*([\d.]+)\)', m1.group(1))] if m1 else []; k3r = [tuple(float(x) for x in q.split(', ')) for q in re.findall(r'\[([\d.]+, [\d.]+)\]', m2.group(1))] if m2 else []
ck('줄 그림자의 양 끝이 부드럽게 풀림: 화면(CSS)과 보내는 그림(_k3)이 같은 값', len(cssr) == 7 and cssr == k3r, (cssr, k3r))
ck('첫 안내: 받기 10초 제한 · 닫은 뒤에는 그림 주소를 안 만듦 · 실패 뒤 누르면 다시 그림', all(x in T for x in ('Promise.race([im.decode(), new Promise((r, j) => setTimeout(j, 10000))])', 'if (this.__k3w !== o) { res(); return; }', "w.st === 'no') { this.__k3w = null;")))
# 5. 히즈클래스 일지
r = subprocess.run([sys.executable, '-X', 'utf8', '-B', os.path.join(HERE, 'class_jr_build.py'), '--check'], capture_output=True, text=True, encoding='utf-8')
ck('class-jr.js = 선생님 카드에서 다시 만든 것과 같음', r.returncode == 0 and '같음' in r.stdout, (r.stdout + r.stderr)[-300:])
ck('히즈클래스 일지: 3D 로고 · 티어 그림을 못 받으면 예전 것으로', jr.count('data-k3l="1"') == 3 and "t.src = 'assets/his-logo.png'" in jr and 'TB[nm] = 2' in jr and 'onerror="' not in jr, jr.count('data-k3l="1"'))
ck('히즈클래스 일지: 넓은 그래프는 그 칸 안에서만 밀림(.jr-gx)', '.jr-card .jr-gx{overflow-x:auto' in jr)
ck('히즈클래스 일지: 그래프 왼쪽 밖에 있는 세로축 숫자가 잘리지 않게 14px 넓혀 둠', '.jr-card .jr-gx{margin-left:-14px;padding-left:14px}' in jr and 'left:-44px;top:' in jr)
# 6. 글자
if '--base' in sys.argv:
    b = subprocess.run(['git', 'show', sys.argv[sys.argv.index('--base') + 1] + ':index.html'], cwd=ROOT, capture_output=True).stdout.decode('utf-8')
    B = cards(tpl(b)); foot = ['-히즈어학원 +| SINCE 2014']
    OK = {J4[0]: foot, J4[1]: foot, J4[2]: foot, J4[3]: ['+{{ profile.teacherLabel }}', '-히즈어학원 · {{ profile.teacherLabel }} +| SINCE 2014'],
          'schoolcap': ['+}} {{ acadRep.c.dateTail'],                                                                  # «응시» 두 글자를 다른 글꼴 칸으로 나눔(보이는 글은 같음)
          'noticecap': ['+⟦sc-for list="{{ nc.titleSeg }}" as="ts"⟧', '-nc.titleOut +ts.t'],                           # 제목을 한글 · 그 밖으로 나눠 굵기를 맞춤(보이는 글은 같음)
          'mileageguide-cap': ['-→']}                                                                                 # 화살표 글자 → 금화 그림   # 원장님 12-24 «히즈어학원은 없애기» · 슬로건 끝까지
    for k, L in B.items():
        if k.startswith('welcomecap'):
            continue                                    # 첫 안내로 바뀐 창
        for i, h in enumerate(L):
            x, y = words(h).split(' '), words(C[k][i]).split(' ')
            d = [(('-' + ' '.join(x[a:b2])) if a < b2 else '') + ((' ' if a < b2 and c < e else '') + '+' + ' '.join(y[c:e]) if c < e else '') for op, a, b2, c, e in difflib.SequenceMatcher(None, x, y, autojunk=False).get_opcodes() if op != 'equal']
            print('      %s %s' % (k, d or '글자 같음'))
            if d != OK.get(k, []):
                R.append(None)
print('-' * 60)
print(' 통과 — %d개' % len(R) if all(R) else ' 실패 %d개 · 허락 밖 글자 %d장' % (R.count(False), R.count(None)))
sys.exit(0 if all(R) else 1)
