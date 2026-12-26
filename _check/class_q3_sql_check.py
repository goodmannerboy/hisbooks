# -*- coding: utf-8 -*-
"""GM1(12-23) «지문 끝 세 문제» SQL 글 검사(운영 DB 에 붙지 않음 · 글만 봄)
Usage: py -3 _check/class_q3_sql_check.py [--base <커밋>] [--undo <되돌리기 글>]
새 class-setup.sql = 바탕(기본 8ef43f1 = 운영 HW1 까지) + 머리 안내 한 줄 + 28/28 → 30/30(두 곳) + 이 절(+ 함께 들어온 «보호자 한 장» 절 · 머리 두 줄) · lec_paper = 바탕의 마지막 정의 + q 한 칸 · 되돌리기 글 = 바탕의 정의 그대로
"""
import io, os, re, subprocess, sys

sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding='utf-8')
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
arg = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
base = subprocess.run(['git', '-C', REPO, 'show', arg('--base', '8ef43f1') + ':class-setup.sql'], capture_output=True).stdout.decode('utf-8').replace('\r\n', '\n')
raw = io.open(os.path.join(REPO, 'class-setup.sql'), encoding='utf-8', newline='').read()
s = raw.replace('\r\n', '\n')
undo = arg('--undo', os.path.join(REPO, '..', 'sql_되돌리기_C.sql'))
MARK = '-- ---------------------------------------------------------------- GM1 (12-23) 지문 끝 세 문제'
HEAD = '--   (GM1 지문 끝 세 문제) '
R = []


def ok(n, c):
    R.append(bool(c))
    print(('통과 ' if c else '실패 ') + n)


def last(t):
    i = t.rindex('create or replace function public.lec_paper(')
    return t[i:t.index('\n$$;\n', i) + 5]


ok('줄 끝 CRLF 뿐', raw.count('\r\n') == raw.count('\n') and raw.count('\r') == raw.count('\n'))
ok('절 하나 · notify 바로 앞', s.count(MARK) == 1 and s.index(MARK) > base.index("notify pgrst, 'reload schema';") - 1)
a, b = s.index(MARK), s.index("notify pgrst, 'reload schema';", s.index(MARK))
sec = s[a:b]
rest = s[:a] + s[b:]
rest = re.sub(r'-- -+ GM1 \(12-23\) 보호자 한 장.*?\n(?=notify pgrst, \'reload schema\';)', '', rest, count=1, flags=re.S)      # 그 절은 class_fam_sql_check.py 가 봄
rest = re.sub(r'^--   \(GM1\) .*\n--        lec_family .*\n', '', rest, count=1, flags=re.M)
rest = '\n'.join(x for x in rest.split('\n') if not x.startswith(HEAD)).replace('30/30', '28/28')
ok('절 · 머리 한 줄 · 통과 수 말고는 바탕과 글자까지 같음', rest == base)
new, old = last(s), last(base)
m = re.sub(r"\n +\|\| case when jsonb_typeof\(e -> 'q'\).*?else '\{\}'::jsonb end\n +order by e_o", ' order by e_o', new, flags=re.S)
ok('lec_paper = 바탕의 마지막 정의 + q 한 칸', m == old and new != old)
code = re.sub(r'--[^\n]*', '', sec)
ok('절 안 = 함수 하나 + 스스로 점검 하나 · drop · alter · grant · revoke · cron 없음', code.count('create or replace function') == 1 and code.count('\ndo $$') == 1 and not re.search(r'\b(drop|alter|grant|revoke|cron|create table|create policy|trigger)\b', code))
ok('스스로 점검 끝 = 되돌림', "raise exception 'LEC_SELFTEST_OK'" in sec)
if os.path.exists(undo):
    u = io.open(undo, encoding='utf-8').read().replace('\r\n', '\n')
    ok('되돌리기 글 = 바탕의 정의 그대로', u.count(old) == 1 and re.sub(r'--[^\n]*\n', '', u.replace(old, '')).split() == ['begin;', 'commit;', 'notify', 'pgrst,', "'reload", "schema';"])
print('통과 %d · 실패 %d' % (sum(R), len(R) - sum(R)))
sys.exit(0 if all(R) else 1)
