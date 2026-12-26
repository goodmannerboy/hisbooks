# -*- coding: utf-8 -*-
"""GM1(12-23) class-setup.sql 글 검사(운영 DB 0 · 글만 봄 · 실제 실행은 game1223/tools/fam_pg*.mjs = PGlite)
Usage: py -3 _check/class_fam_sql_check.py [--base <커밋>] [--out <GM1 을 뺀 글을 적을 자리>]
GM1 «보호자 한 장» 절 · 머리 안내 두 줄(그리고 함께 들어온 «지문 끝 세 문제» 절 · 머리 한 줄) · 점검 30/30(두 곳)을 빼면 바탕과 한 글자도 같은지 · 더하기만인지(앞 함수 다시 정의 0) · 권한 · 줄 끝"""
import argparse, os, re, subprocess, sys

sys.stdout.reconfigure(encoding='utf-8')
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser()
ap.add_argument('--base', default='8ef43f1'); ap.add_argument('--out', default='')
o = ap.parse_args()
R = []


def ok(n, t, d=''):
    R.append(bool(t)); print(('통과 ' if t else '실패 ') + n + ('' if t else ' · %s' % (d,)))


raw = open(os.path.join(REPO, 'class-setup.sql'), 'rb').read()
base = subprocess.run(['git', '-C', REPO, 'show', o.base + ':class-setup.sql'], capture_output=True, check=True).stdout
ok('줄 끝 = 모두 CRLF · BOM 없음', raw.count(b'\n') == raw.count(b'\r\n') and not raw.startswith(b'\xef\xbb\xbf'))
new, old = (x.decode('utf-8').replace('\r\n', '\n') for x in (raw, base))
Q3 = r'-- -+ GM1 \(12-23\) 지문 끝 세 문제'
m = re.search(r"-- -+ GM1 \(12-23\) 보호자 한 장.*?(?=\n(?:%s|notify pgrst, 'reload schema';))" % Q3, new, re.S)
ok('GM1 «보호자 한 장» 절 하나 · 그 아래는 «지문 끝 세 문제» 절이나 notify', m and len(re.findall(r'-- -+ GM1 \(12-23\)', new)) == 2)
sec = m.group(0) + '\n' if m else ''
rest = new.replace(sec, '', 1)
rest = re.sub(Q3 + r".*?\n(?=notify pgrst, 'reload schema';)", '', rest, count=1, flags=re.S)      # 그 절은 class_q3_sql_check.py 가 봄
rest = re.sub(r'^--   \(GM1 지문 끝 세 문제\) .*\n', '', rest, count=1, flags=re.M)
head = re.findall(r'^--   \(GM1\) .*\n--        lec_family .*\n', rest, re.M)
ok('머리 안내 두 줄', len(head) == 1, len(head))
rest = rest.replace(head[0] if head else '', '', 1)
ok('점검 30/30 두 곳', rest.count('점검 30/30 통과') == 2)
rest = rest.replace('점검 30/30 통과', '점검 28/28 통과')
ok('나머지 = 바탕과 한 글자도 같음', rest == old, [len(rest), len(old)])
fn = re.findall(r'create or replace function public\.(\w+)', sec)
was = set(re.findall(r'create or replace function public\.(\w+)', old))
ok('새 함수 일곱 · 앞 함수 다시 정의 0', len(set(fn)) == 7 and not set(fn) & was, [fn, set(fn) & was])
dr = set(re.findall(r'^\s*drop function if exists public\.(\w+)', sec, re.M))
ok('앞 표 · 앞 함수를 바꾸거나 지우는 줄 0', not re.search(r'^\s*(alter table(?! public\.lec_cheer)|drop table|truncate)\b', sec, re.M | re.I) and dr <= set(fn), dr - set(fn))
ok('표 lec_cheer = RLS 켬 · 표 권한 거둠', re.search(r'alter table public\.lec_cheer enable row level security', sec) and re.search(r'revoke all on (table )?public\.lec_cheer', sec))
gr = sorted(re.findall(r'public\.(\w+)', ' '.join(re.findall(r'^grant execute on function (.*)$', sec, re.M))))
ok('밖에서 부르는 것 = 둘뿐', gr == ['lec_cheer_put', 'lec_family'], gr)
ok('여는 함수 search_path 고정', sec.count('security definer') <= sec.count('set search_path'), [sec.count('security definer'), sec.count('set search_path')])
if o.out:
    open(o.out, 'wb').write(rest.replace('\n', '\r\n').encode('utf-8'))
print('합계 %d · 통과 %d · 실패 %d' % (len(R), sum(R), len(R) - sum(R)))
sys.exit(0 if all(R) else 1)
