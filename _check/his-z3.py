# -*- coding: utf-8 -*-
"""
관리 화면 · 키오스크 3D 검사 (his-z3) — §8-294
----------------------------------------------
누르는 단추 · 바로가기 · 머리 · 키오스크의 3D 꾸밈이 제자리에 있고, 평평하게 두기로 한 곳은 그대로인지 글과 파일만 본다(몇 초 · 브라우저 안 엶).

    py _check/his-z3.py                  # 지금 폴더
    py _check/his-z3.py --base 63edd0e   # 바탕(v33.435)과 견줌 — 학부모께 가는 카드는 한 글자도 달라지면 안 됨
"""
import io, json, os, re, subprocess, sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace', line_buffering=True)
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); R = []


def ck(name, cond, info=''):
    R.append(bool(cond)); print('  %s %s%s' % ('OK  ' if cond else '실패', name, '' if cond or info == '' else ' — ' + str(info)[:500]))


def tpl(s):
    i = s.index('<script type="__bundler/template">'); return json.JSONDecoder().raw_decode(s[s.index('"', s.index('>', i)):])[0]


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


def tags(t, a):
    """a 가 든 여는 태그들"""
    return [t[t.rfind('<', 0, m.start()):t.index('>', m.start()) + 1] for m in re.finditer(re.escape(a), t)]


src = open(os.path.join(ROOT, 'index.html'), encoding='utf-8', newline='').read(); T = tpl(src); M = T[:T.index('</x-dc>')]
adm = open(os.path.join(ROOT, 'class-admin.html'), encoding='utf-8', newline='').read()
print('=' * 60 + '\n 관리 화면 · 키오스크 3D 검사 (his-z3 · §8-294)\n' + '=' * 60)

# 1. 그림 (v33.449 · §8-317 에서 첫 화면의 큰 물고기 로고 한 장을 빼고 벽의 돋을새김으로 바꿈 → 20장에서 19장 · v33.458 · §8-336 에서 숫자 단추 여섯 모양을 zkey 한 장에 모음 → 18장)
use = set(re.findall(r'assets/k3/(z[a-z0-9]+)\.webp', T + adm))
for m in re.finditer(r"(?:get\(|const L = )\[('z[^\]]+)\]", T): use |= set(re.findall(r'z[a-z0-9]+', m.group(1)))
use = sorted(use)
have = sorted(f[:-5] for f in os.listdir(os.path.join(ROOT, 'assets', 'k3')) if re.match(r'z[a-z0-9]+\.webp$', f)); kb = sum(os.path.getsize(os.path.join(ROOT, 'assets', 'k3', f + '.webp')) for f in have) / 1024
ck('쓰는 그림 %d장이 모두 있고, 안 쓰는 그림 없음(%.0fKB)' % (len(use), kb), use == have and len(use) == 18 and kb < 300, [sorted(set(use) ^ set(have)), kb])

# 2. 키오스크
KK = [x for x in tags(M, 'data-kk="{{ kk.key }}"')]
ck('숫자 단추: 그림이 없어도 예전 단추 모양이 그대로 있음', len(KK) == 1 and 'background:{{' in KK[0] and 'box-shadow:' in KK[0], KK)
ck('숫자 단추: 그림이 다 온 뒤에만 바꿈(html.z3k · z3p)', T.count("classList.add('z3k')") == 1 and T.count("classList.add('z3p')") == 1 and '.z3k [data-kk]::before' in T)
ck('그림은 키오스크를 켤 때만 받음', T.count('this._z3Load();') == 2 and 'if (this.state && this.state.kiosk) { this._paintDots(); this._paintClk(); this._z3Load(); }' in T)
ch = tags(M, 'class="z3c"')
ck('캐릭터 자리는 하나 · 축하하는 날에만(생일 · 티어 · 등원 수 · 과제 연속 · 첫 등원)', len(ch) == 1 and M.count('value="{{ kFxCh }}"') == 1 and set(re.findall(r'\.z3c\[data-p=(\w+)\]', T)) == {'yay', 'gem', 'num', 'pot'})
ck('첫 화면은 로고만(원장님 12-25 · v33.449 부터 벽의 돋을새김) · «전화번호 뒤 4자리»', 'zfish' not in T and 'z3w' not in T and 'class="kio-scr"' in M and T.count('뒷 4자리') == 0 and M.count('>전화번호 <b>뒤 4자리</b>를 눌러주세요</div>') == 1)
ck('로고(벽의 돋을새김)와 캐릭터는 한 화면에 같이 안 나옴', "kFxRel: (this._kZ3(S.checkinResult) ? '0' : '1')" in T and M.count('class="kio-res" data-krel="{{ kFxRel }}"') == 1 and '.kio-res[data-krel="0"]' in T)

# 3. 관리 앱
three = [M[m.start():m.start() + 900] for m in re.finditer(r'<button[^>]*(?:onclick="\{\{ saveBulk \}\}"|background:\{\{ bulkFlow\.)', M)]
ck('일간 세 걸음(1 저장 · 2 적립 확정 · 3 카톡 전송)은 평평한 그대로', len(three) >= 3 and not any('z3' in x[:x.index('>') + 1] for x in three), len(three))
pv = [x for x in re.findall(r'<button[^>]*>', M) if 'data-preview-btn' in x]
ck('일간 학생마다 있는 «저장 후 미리보기»도 평평한 그대로', len(pv) >= 1 and not any('z3' in x for x in pv), len(pv))
ck('«복사됨»이 끝난 뒤 단추에 테가 남지 않게 하는 줄', '{border-color:transparent !important}' in T)
cls = sorted(set(re.findall(r'\bz3[a-z0-9]+', ' '.join(re.findall(r'class="([^"]*z3[^"]*)"', M)))))
miss = [c for c in cls if '.' + c not in T]
ck('붙인 이름표 %d가지마다 꾸밈이 있음' % len(cls), len(cls) >= 14 and not miss, miss)
ck('바로가기 네 칸 · 시작 단추 · OT', all(M.count(x) == 1 for x in ('z3ti z3t1 z3o1', 'z3ti z3o2', 'z3ti z3o3', 'z3ti z3o4')) and M.count('class="z3sv"') == 1 and M.count('class="z3sv z3s2"') == 1)
ck('바로가기 그림은 여섯 장이 다 온 뒤에만(html.z3a) · 그 전에는 선 그림', T.count("classList.add('z3a')") == 1 and '.z3a .z3ti>svg' in T)
bad = [x[:160] for x in tags(M, 'class="z3') if re.search(r'class="z3(?:bg|gd|ti)\b', x) and re.search(r'(?<=[";])(?:background|box-shadow):', x)]
ck('도드라진 단추에 옛 바탕 · 그림자가 겹쳐 남지 않음', not bad, bad)

# 4. 학부모께 가는 카드 · 학생 일지
C = cards(T)
ck('그림으로 나가는 카드 %d장에는 이 꾸밈이 하나도 없음' % sum(map(len, C.values())), len(C) >= 10 and not [k for k, L in C.items() for h in L if re.search(r'class="[^"]*\bz3|data-z3', h)])

# 5. 히즈클래스 관리
ck('히즈클래스 관리: 로고 · 고른 메뉴 · 오늘 카드 셋 · 단추', adm.count('<style id="z3-adm">') == 1 and all(adm.count('"tcd z3%s"' % x) == 1 for x in 'qbr') and adm.count('id="z3Wm"') == 1 and all(x in adm for x in ('zask.webp', 'zring.webp', 'zcal.webp')))
ck('히즈클래스 관리: 메뉴가 미끄러지는 동안은 지금 움직임 그대로', '.k2 .side .tabs:not(.mv) .ni.on{' in adm)

# 6. 바탕과 견줌
if '--base' in sys.argv:
    b = sys.argv[sys.argv.index('--base') + 1]
    old = subprocess.run(['git', '-C', ROOT, 'show', b + ':index.html'], capture_output=True).stdout.decode('utf-8'); CB = cards(tpl(old))
    ck('카드 틀이 바탕(%s)과 한 글자도 다르지 않음' % b, CB == C, [k for k in set(C) | set(CB) if C.get(k) != CB.get(k)])
    for f in ('class-jr.js', 'class-print.js', 'class-api.js', 'class-sw.js'):      # class.html 은 v33.449(§8-317)에서 로그인 화면이 바뀜 → 로그인 말고는 그대로인지 his-lg317.py 가 봄
        o = subprocess.run(['git', '-C', ROOT, 'show', b + ':' + f], capture_output=True).stdout
        ck('학생 앱 파일 그대로: ' + f, o == open(os.path.join(ROOT, f), 'rb').read())
print('-' * 60 + '\n %d개 가운데 %d개 통과' % (len(R), sum(R))); sys.exit(0 if all(R) else 1)
