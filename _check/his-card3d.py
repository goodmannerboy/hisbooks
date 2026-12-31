# -*- coding: utf-8 -*-
"""
카드 3D 검사 (his-card3d) — §8-292 · §8-293(그래프) · §8-300(성취도평가 통지서) · §8-333(카톡 그림 열 장)
--------------------------------------------------
보내는 그림 카드와 히즈클래스 일지의 3D 꾸밈이 제자리에 있는지 글과 파일만 본다(몇 초 · 브라우저 안 엶).

    py _check/his-card3d.py                     # 지금 폴더
    py _check/his-card3d.py --base 952f169      # 바로 앞 판 카드와 글자까지 견줌 — 허락하신 것 밖에 달라진 글자가 있으면 걸림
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
    h = re.sub(r'<sc-if value="\{\{ (?:ex|profile)\.weakAny \}\}"[^>]*>', '', h)      # «최근 시험» 꼬리표의 자리만 잡는 조건(보이는 글은 같음)
    h = re.sub(r'<(sc-if|sc-for)\b[^>]*>', lambda m: '⟦' + re.sub(r' hint-placeholder-\w+="[^"]*"', '', m.group(0)[1:-1]) + '⟧', h)
    return ' '.join(re.sub(r'<[^>]*>', ' ', h).split())


src = open(os.path.join(ROOT, 'index.html'), encoding='utf-8', newline='').read()
T = tpl(src); C = cards(T)
jr = open(os.path.join(ROOT, 'class-jr.js'), encoding='utf-8').read()
J4 = ['cap-{{ s.studentId }}', 'monthcap-{{ ms.sid }}', 'counselcap', 'profilecap']

print('=' * 60 + '\n 카드 3D 검사 (his-card3d · §8-292 · 293 · 300)\n' + '=' * 60)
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
ck('오늘 수업 내용 · 다음 수업 과제는 제목과 밑줄만', C[J4[0]][0].count('data-k3="t"') == 1 and C[J4[0]][0].count('data-k3="u"') == 2)     # u 하나는 §8-333 머리 아래 줄
ck('네 일지에 캐릭터 없음(원장님 12-24)', not any(x in C[k][0] for k in J4 for x in ('his_fish', 'wel.webp')))
# 3. 그림으로 뽑을 때 깨지는 꼴
bad = [(k, p) for k, L in C.items() for h in L for p in (r'background-clip:\s*text', r'box-shadow:[^;"]*\binset\b', r'mask-image', r'border-image', r'object-fit') if re.search(p, h)]
ck('카드 틀에 그림 엔진이 못 그리는 꾸밈 0', not bad, bad)
ck('카드 글꼴 조각 둘 모두 «A · ₩»는 Pretendard 로', T.count('unicode-range: U+0-40, U+42-20A8, U+20AA-10FFFF;') == 2)
ck('실행 코드: _k3 는 _capFit 다음 _stripZeroSizeBg 안에서 · 미리보기는 그림 없이', 'if (!view) { this._k3W(root, 0); this._k3(root); this._k3W(root, 1); } }' in T and 'this._stripZeroSizeBg(clone, 1);' in T)
# 3-2. 새 바탕 · 머리판 · 위쪽 둥근 모서리(§8-333)
K9 = J4 + ['schoolcap', 'intakecap', 'noticecap']
ck('벽 바탕과 머리판 표시: 일지 · 시험 리포트 = j, 통지서 · 공지 = h, 장학마일리지 안내 · 급여명세서는 그대로', all('data-k3w="j"' in C[k][0][:400] for k in J4) and 'data-k3w="j"' in C['examcap'][0][:400] and all('data-k3w="h"' in h[:400] for h in (C['examcap'][1], C['schoolcap'][0], C['intakecap'][0], C['noticecap'][0]))
   and not any('data-k3w' in C[k][0] for k in ('paycap', 'mileageguide-cap')))
ck('그 카드들의 바탕은 #F8F4E5 하나', all(re.search(r'style="[^"]*background-color:\s*#F8F4E5', h[:900]) for k in K9 + ['examcap'] for h in C[k]))
ck('벽과 머리판은 찍을 때 캔버스로(_k3W) · 월간 · 성적 · 종합은 좌우가 맞는 판으로(_capPair), 실패하면 예전 방법(_cap2Cols)', T.count('_k3W(root, step) {') == 1 and T.count('_capPair(clone, id, R, pre)') >= 2 and T.count('_cap2Cols(clone)') >= 2)
ck('공지 본문에 초록 글자 없음(원장님 12-29)', not re.search(r'(?<![-\w])color:\s*(?:#154931|#0C4631|#184831|#1D5A3E|#2F5C46|var\(--(?:green|success|text-link))', C['noticecap'][0][C['noticecap'][0].index('data-k3p="s"'):]))
ck('옛 웰컴 그림과 글꼴은 남겨 둠(열려 있던 옛 화면이 씀)', all(os.path.exists(os.path.join(ROOT, 'assets/k3', f)) for f in ('wel.webp', 'wel_b.webp', 'eb.woff', 'ebi.woff', 'nrel_b.webp')))
ck('지금 웰컴 그림 = wel_c.webp(§8-349) · 앱 기능에 학습 폴더와 OMR 이 든 새 그림', os.path.exists(os.path.join(ROOT, 'assets/k3/wel_c.webp')) and T.count("im.src = 'assets/k3/wel_c.webp'") == 1 and 'wel_b' not in T)
# 4. 등록 확정 창
ck('등록 확정 창은 하나 · <main> 밖', T.count('data-welw="1"') == 1 and T.index('data-welw="1" style') < T.index('<main class="scroll-y"'))
ck('창의 단추: 그림 복사 · 안내 글 복사 · 방금 등록 취소 · 닫기', all(x in T for x in ('welcome.onCopy', 'welcome.onText', 'welcome.onRevert', 'welcome.onClose')) and 'class.html?i=1' in T)
ck('등록한 학생의 웰컴 카드 다시 열기(§8-352): 단추 하나 · «방금 등록 취소»는 처음 확정한 때만', T.count('data-wel-re="1"') == 1 and T.count('openWelAgain()') == 2 and '<sc-if value="{{ welcome.fresh }}"' in T)
# 4-2. 그림을 못 받거나 한 번 실패했을 때
ck('한마디 판 넷에 딥그린 바탕색(일간 «복사»가 다시 찍을 때 배경 그림을 모두 지움) · 히즈클래스 셋도', all(re.search(r'data-k3p="n"[^>]*style="background:#0C4631 linear-gradient', C[k][0]) for k in J4) and jr.count('background:#0C4631 linear-gradient') >= 3)
ck('마일리지 안내: 왕좌 · 알약 · 금줄 · 금화마다 못 받았을 때의 모양', len(re.findall(r'<img src="assets/k3/(?:throne|gpill|gband|gcoin)\.webp" data-k3f="[^"|]*\|[^"|]+"', C['mileageguide-cap'][0])) == 4 and '%%' not in C['mileageguide-cap'][0] and "getAttribute('data-k3f')" in T and re.search(r"emblem-' \+ '161514131211100908070605040302'", T) is not None)
ck('3D 로고를 못 받으면 예전 로고 · 너비를 적어 두어 학원 이름과 겹치지 않음(글자 자리를 재는 때에 그림이 아직 없을 수 있음)', "['width:89px;height:45px;flex:none;', 'assets/his-logo.png']" in T and "'width:89px;height:45px;flex:none'; t.src = 'assets/his-logo.png'" in jr)
m1 = re.search(r'\.k3rs\{--e:1px;left:-4px;right:-4px;-webkit-mask-image:linear-gradient\(90deg,(.*?)\);\}', T); m2 = re.search(r"contains\('k3rs'\)\).*?\[(\[\.25, 0\].*?)\]\.forEach", T)
cssr = [(float(d), float(v)) for v, d in re.findall(r'rgba\(0,0,0,([\d.]+)\) calc\(var\(--e\)\*([\d.]+)\)', m1.group(1))] if m1 else []; k3r = [tuple(float(x) for x in q.split(', ')) for q in re.findall(r'\[([\d.]+, [\d.]+)\]', m2.group(1))] if m2 else []
ck('줄 그림자의 양 끝이 부드럽게 풀림: 화면(CSS)과 보내는 그림(_k3)이 같은 값', len(cssr) == 7 and cssr == k3r, (cssr, k3r))
ck('첫 안내: 받기 10초 제한 · 닫은 뒤에는 그림 주소를 안 만듦 · 실패 뒤 누르면 다시 그림', all(x in T for x in ('Promise.race([im.decode(), new Promise((r, j) => setTimeout(j, 10000))])', 'if (this.__k3w !== o) { res(); return; }', "w.st === 'no') { this.__k3w = null;")))
# 4-3. 성취도 통지서 — 두 단으로 접히는 그림에서 막대 칸이 글자 폭으로 줄지 않게(지난 시험이 없는 학생의 막대가 통째로 사라졌던 것 · §8-293)
ck('성취도 통지서: 영역 막대 칸을 끝까지 폄', '<div data-scp="bars" style="width:100%;"><sc-for list="{{ acadRep.c.areas }}"' in C['schoolcap'][0])
# 4-4. 성취도 통지서의 좌우 대칭 배치와 3D(§8-300 · 원장님 12-26)
z = C['schoolcap'][0]; zr = z[z.index('data-scp="donut"'):]; zr = zr[zr.index('<svg'):zr.index('</svg>')]
ck('성취도 통지서 3D: 로고 · 머리 글자 · 금빛 줄 · 점수 고리 · 막대 · 한마디 판 · 맨 아래 한 줄', z.count('src="assets/k3/logol.webp"') == 1 and re.search(r'data-k3f="[^"|]*\|assets/his-logo-light\.png"', z) is not None and len(re.findall(r'data-k3="', z)) >= 8 and z.count('class="k3bt"') == 1 and z.count('class="k3bf"') == 1 and z.count('class="k3bf w"') == 1 and re.search(r'data-scp="note" data-k3p="n" style="background:#FFFEFA linear-gradient', z) is not None and z.count('data-k3foot="1"') == 1 and words(z).endswith('Excellence in English, HIS | SINCE 2014') and z.count('class="k3r u"') == 1, words(z)[-60:])
ck('성취도 통지서: 점수 고리는 이름표(id) 없이 겹친 동그라미로 · 화면 카드와 거울이 함께 있어도 섞이지 않음', zr.count('<circle') >= 6 and 'id="' not in zr and 'url(#' not in zr and '<filter' not in zr, zr.count('<circle'))
ck('성취도 통지서: 배치 표시가 다 있고 _capShape 가 새 배치부터 해 봄(안 맞으면 예전 두 단)', all(len(re.findall('data-scp="%s"' % k, z)) == 1 for k in ('score', 'donut', 'facts', 'area', 'areagrid', 'bars', 'radar', 'map', 'maphead', 'cells', 'wrong', 'note')) and z.count('data-scc="1"') == 1 and T.count("if (id === 'schoolcap' && this._capSchool(clone, base, R)) return;") == 1 and T.count('_capSchool(clone, base, R) {') == 1)
ck('성취도 통지서: 휴대폰 규칙은 화면의 카드에만(보내는 그림의 사본은 data-exfit-in 밖)', T.count('#schoolcap ') > 0 and T.count('#schoolcap ') == T.count('[data-exfit-in]>#schoolcap '), (T.count('#schoolcap '), T.count('[data-exfit-in]>#schoolcap ')))
# 5. 히즈클래스 일지
r = subprocess.run([sys.executable, '-X', 'utf8', '-B', os.path.join(HERE, 'class_jr_build.py'), '--check'], capture_output=True, text=True, encoding='utf-8')
ck('class-jr.js = 선생님 카드에서 다시 만든 것과 같음', r.returncode == 0 and '같음' in r.stdout, (r.stdout + r.stderr)[-300:])
ck('히즈클래스 일지: 3D 로고 · 티어 그림을 못 받으면 예전 것으로', jr.count('data-k3l="1"') == 3 and "t.src = 'assets/his-logo.png'" in jr and 'TB[nm] = 2' in jr and 'onerror="' not in jr, jr.count('data-k3l="1"'))
ck('히즈클래스 일지: 넓은 그래프는 그 칸 안에서만 밀림(.jr-gx)', '.jr-card .jr-gx{overflow-x:auto' in jr)
ck('히즈클래스 일지: 그래프 왼쪽 밖에 있는 세로축 숫자가 잘리지 않게 14px 넓혀 둠', '.jr-card .jr-gx{margin-left:-14px;padding-left:14px}' in jr and 'left:-44px;top:' in jr)
# 5-2. 그래프 3D(§8-293 · 원장님 12-25 «진행»): 선 · 점 · 가로 막대만
def gid(h):
    """그래프의 이름표(빛 g · 그림자 b · 넓이 a): 적어 둔 것 · 부르는 것"""
    return sorted(re.findall(r'id="(k[0-9][abg])"', h)), sorted(set(re.findall(r'url\(#(k[0-9][abg])\)', h)))


for k, want in ((J4[1], ['k8a', 'k8b', 'k8g']), (J4[2], ['k9b', 'k9g']), (J4[3], ['k4a', 'k4b', 'k4g', 'k5b', 'k5g'])):
    a, b = gid(C[k][0])
    ck('%s: 그래프의 빛 · 그림자 이름표가 짝이 맞음' % k, a == want and b == want, (a, b))
ck('이름표는 앱 전체에서 한 번씩만', len(gid(T)[0]) == len(set(gid(T)[0])) == 10, gid(T)[0])
z = C[J4[1]][0]; z = z[z.index('월간 영역별 성장 비교'):]; z = z[z.index('<svg'):z.index('</svg>')]
ck('월간 «영역별 성장 비교»는 평평하게(선 다섯이 겹침)', 'url(#' not in z and '<filter' not in z and len(z) > 200, len(z))
z = C[J4[3]][0]; z = z[z.index('시험 항목별 전체 평균'):]; z = z[z.index('<svg'):z.index('</svg>')]
ck('종합 오각형 · 리듬의 세로 막대는 평평하게', 'url(#' not in z and '<div style="height:{{ ry.h }};background:{{ ry.bg }};border-radius:3px 3px 0 0;"></div>' in C[J4[3]][0])
ck('가로 막대는 모두 3D(월간 항목별 · 성적 취약 유형 · 종합 영역별과 자주 틀리는 유형) · 옛 납작한 홈 0', [C[k][0].count('class="k3bt"') for k in J4] == [0, 1, 1, 2] and not any('background:#EFECE0;border-radius:999px;overflow:hidden' in C[k][0] for k in J4))
ck('취약 유형: «최근 시험»이 없는 줄도 같은 자리를 비워 둠(홈 길이가 줄마다 같음) · 작은 값도 순위대로', C[J4[2]][0].count('{{ ex.weakAny }}') == 1 and C[J4[3]][0].count('{{ profile.weakAny }}') == 1 and T.count('pct: Math.max(5, sh)') == 2 and 'Math.max(9, sh)' not in T)
ck('히즈클래스: 이름표마다 그릴 때 꼬리가 붙음(썸네일 · 본문 · 크게 보기가 한 화면) · 옛 일지의 «최근 시험»도 셈', jr.count("o+=u;") == 13 and not re.search(r'url\(#k[0-9][abg]\)|id="k[0-9][abg]"', jr) and jr.count(',u=uq();') == 2 and 'if(tr(wa(R)))' in jr and '.jr-card .k3ws{width:66px}' in jr, jr.count("o+=u;"))
ck('종합 오각형: 이름표가 가운데에서 같은 거리(120 · 꼭짓점이 «100%»의 1 을 가리지 않음) · 월간 추이: 100 에 가까운 날의 알약이 제목 옆 글을 덮지 않음', 'lr = 84, lcX = 120, lcY = 103;' in T and 'text-align:center;line-height:1.15;white-space:nowrap;' in C[J4[3]][0] and C[J4[1]][0].count('top:max({{ d.lt }}%, 29px);') == 1 and jr.count('%, 29px);transform:translate(-50%,-170%)') == 1)
# 6. 글자
if '--base' in sys.argv:
    b = subprocess.run(['git', 'show', sys.argv[sys.argv.index('--base') + 1] + ':index.html'], cwd=ROOT, capture_output=True).stdout.decode('utf-8')
    B = cards(tpl(b)); D3 = 'data-k3foot' in b; foot = ['-히즈어학원 +| SINCE 2014']
    OK = {J4[0]: foot, J4[1]: foot, J4[2]: foot, J4[3]: ['+{{ profile.teacherLabel }}', '-히즈어학원 · {{ profile.teacherLabel }} +| SINCE 2014'],
          'schoolcap': ['+}} {{ acadRep.c.dateTail'],                                                                  # «응시» 두 글자를 다른 글꼴 칸으로 나눔(보이는 글은 같음)
          'noticecap': ['+⟦sc-for list="{{ nc.titleSeg }}" as="ts"⟧', '-nc.titleOut +ts.t'],                           # 제목을 한글 · 그 밖으로 나눠 굵기를 맞춤(보이는 글은 같음)
          'mileageguide-cap': ['-→']}                                                                                 # 화살표 글자 → 금화 그림   # 원장님 12-24 «히즈어학원은 없애기» · 슬로건 끝까지
    if D3:
        OK = {'welcomecap': ['-매일 +수업한 날']} if '일간 성장일지가 매일 저녁' in b else {}   # 바탕이 이미 3D 판(v33.433 부터)이면 글자는 그대로 · 첫 안내의 «매일 저녁» → «수업한 날 저녁»만 허락(원장님 12-25 · v33.435)
    if 'data-scp="score"' not in tpl(b):                        # 통지서가 새 판(§8-300)이 되기 전 바탕: 막대 색 갈림 · 한마디 제목 · 맨 아래 슬로건만 허락
        OK['schoolcap'] = OK.get('schoolcap', []) + ['+⟦sc-if value="{{ ar.nk }}"⟧ ⟦sc-if value="{{ ar.wk }}"⟧', '-NOTE FOR YOU +Note for You " "', '-· 히즈어학원 +| SINCE 2014']
    if 'data-k3w=' not in b:                               # 바탕이 §8-333(카톡 그림 열 장 새 디자인) 앞 판이면 허락하신 글자만
        NM73 = ['-examReport.studentName +examReport.studentTitle', '-학생']
        OK[('examcap', 0)] = NM73 + foot                     # 시험 리포트 이름 줄도 네 일지와 같은 꼴(원장님 12-29) · 맨 아래도 슬로건 끝까지
        OK['profilecap'] = ['-{{ profile.exLastLab }}', '+⟦sc-if value="{{ profile.hasExam }}"⟧', '-⟦sc-if value="{{ profile.hasExam }}"⟧',      # 그림에 안 나오던 끝 점수 글자를 뺌(머리 줄에 이미 있음) · 시험 목록을 한 상자로
                            '+⟦sc-if value="{{ profile.noExam }}"⟧ {{ profile.examKinds }} 누계 ({{ profile.examCount }}건)']
        OK['noticecap'] = ['-EXCELLENCE IN ENGLISH, HIS SINCE 2014 +⟦sc-if value="{{ nc.hasSheet }}"⟧', '+⟦sc-for list="{{ nc.paras }}" as="np"⟧ ⟦sc-for list="{{ np.segs }}" as="sg"⟧', '-nc.body +sg.t',
                           '+⟦sc-for list="{{ nr.vs }}" as="vp"⟧', '-nr.v +vp.t', '-히즈어학원 +Excellence in English, HIS | SINCE 2014']                       # 문단 나누기 · 날짜 굵게(보이는 글은 같음) · 슬로건은 오른쪽 아래로(원장님 12-29)
    if 'data-wk-st=' not in b:                              # 바탕이 §8-334 앞 판이면: 일간 카드의 RECENT 줄이 빠지고 연속 출석은 출결 칸 · 다음 수업은 과제 칸으로(원장님 12-29 «이번안으로 올려»)
        OK[J4[0]] = OK.get(J4[0], []) + ['+⟦sc-if value="{{ s.wk.stHas }}"⟧ 연속 출석 {{ s.wk.streak }} 회',
                                         '-⟦sc-if value="{{ s.wk.has }}"⟧ RECENT {{ s.wk.n }} ⟦sc-for list="{{ s.wk.dots }}" as="wd"⟧ {{ wd.lb }} 연속 출석 {{ s.wk.streak }} 회 ⟦sc-if value="{{ s.wk.hasNext }}"⟧ 다음 수업 {{ s.wk.nD }} ⟦sc-if value="{{ s.wk.nHasT }}"⟧ {{ s.wk.nT }} ⟦sc-if value="{{ s.wk.nMk }}"⟧ 보강 ⟦sc-if value="{{ s.wk.nNote }}"⟧ {{ s.wk.nNote }}',
                                         '+}} ⟦sc-if value="{{ s.wk.hasNext }}"⟧ 다음 수업 ⟦sc-if value="{{ s.wk.nMk }}"⟧ 보강 {{ s.wk.nD }}⟦sc-if value="{{ s.wk.nHasT }}"⟧ {{ s.wk.nT }} ⟦sc-if value="{{ s.wk.nNote }}"⟧ {{ s.wk.nNote']
    for k, L in B.items():
        if k.startswith('welcomecap') and not D3:
            continue                                    # 첫 안내로 바뀐 창
        for i, h in enumerate(L):
            x, y = words(h).split(' '), words(C[k][i]).split(' ')
            d = [(('-' + ' '.join(x[a:b2])) if a < b2 else '') + ((' ' if a < b2 and c < e else '') + '+' + ' '.join(y[c:e]) if c < e else '') for op, a, b2, c, e in difflib.SequenceMatcher(None, x, y, autojunk=False).get_opcodes() if op != 'equal']
            print('      %s %s' % (k, d or '글자 같음'))
            if d != OK.get((k, i), OK.get(k, [])):
                R.append(None); print('      ↑ 허락 밖')
print('-' * 60)
print(' 통과 — %d개' % len(R) if all(R) else ' 실패 %d개 · 허락 밖 글자 %d장' % (R.count(False), R.count(None)))
sys.exit(0 if all(R) else 1)
