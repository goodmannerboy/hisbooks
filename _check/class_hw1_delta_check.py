# -*- coding: utf-8 -*-
"""HW1(12-15 하원을 찍으면 그날 성장일지의 하원 칸) 운영 SQL 다섯 만들기와 검사(운영 DB 에 붙지 않음 · 글만 만듦)
Usage:
  py -3 _check/class_hw1_delta_check.py [--write] [--out <폴더>] [--sql <class-setup.sql>] [--base <커밋>]

- 바탕 = git show <커밋>:class-setup.sql(기본 bd4e7e6 = main · HK1 까지 넣은 운영과 같은 글 = 2b005a9 · sha256 052e15d1…)
- HW1 절 = class-setup.sql 의 HW1 표시 줄부터 notify 앞까지(글자 그대로)
- 덧대기 = 머리 do 블록(HW1_BASE_MISMATCH) + 한 거래 지킴(HW1_NOT_ONE_TX) + HW1 절 + notify + 통과 select(begin · commit 없음 · LF)
  머리 블록이 견주는 것 = 운영 지문 넷(lec 함수 수 · 몸통 md5 · 표 칸 수 · 정책 수 = 바탕) · HW1 이 다시 적거나 부르는 바탕 함수(몸통 md5 · 같은 이름 수) · HW1 함수 · 칸 · 새 cron 일 his-hw-sync 가 아직 없음 ·
  lec_journal_rid 색인 · 끄개 줄 · cron 일 his-ck-scan 명령이 CK1 글 그대로(HW1 은 이 일을 건드리지 않음 · 넣기 전 jobid · 명령을 적어 두고
  통과 select 가 «그대로»인지 봄)
- 시험 실행 = hw1.dry = 1(새 cron 일도 안 만듦 · cron 은 하나도 안 건드림) + 덧대기(스스로 점검 = 임시 함수) + 넣은 뒤 확인(진짜 main 한 번 셈 ·
  큰 가짜 자료 시간 · 크기 · his-ck-scan 그대로 · his-hw-sync 없음) + plpgsql_check + 되돌리기 글 그대로 + 되돌린 뒤 확인 +
  끝에서 일부러 오류(HW1_DRYRUN_OK / HW1_DRYRUN_FAIL · 통째로 되돌림)
- 되돌리기 = 머리 do 블록(HW1_UNDO_MISMATCH) + 새 cron 일 his-hw-sync 먼저 지움(cron.job 이 안 보이면 HW1_UNDO_CRON 으로 멈춤 = 함수를 안 지움) +
  lec__feed 를 JN1 글로 + lec__hw_sync 지움 + 칸 둘 지움(his-ck-scan 은 안 건드림)
- 넣은 뒤 확인 · 운영 지문 = select 만(함수를 부르지 않음)
- 새 class-setup.sql = 바탕 + 머리 안내 둘(HK1 안내 셋째 줄 다음) + 27/27 → 28/28(두 곳) + HW1 절(그 밖 글자는 바탕 그대로)인지 봄
- --write 없으면 파일이 만들 글과 바이트 같은지만 봄
"""
import io, os, re, subprocess, sys

sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import class_r1_delta_check as r1   # noqa: E402
import class_cdl_delta_check as cdl   # noqa: E402

q, md5, sha, funcs, alive = r1.q, r1.md5, r1.sha, r1.funcs, r1.alive
HW1_MARK = '-- ---------------------------------------------------------------- HW1 (12-15) 하원을 찍으면 그날 성장일지의 하원 칸 · 스물여덟째 스스로 점검'
NOTIFY = "\nnotify pgrst, 'reload schema';"
# 바탕 = main bd4e7e6 class-setup.sql(= HK1 까지 넣은 운영 · 12-21 02:00 KST · 함수 291 · md5 b7b79b41… · 칸 399 · 정책 9) · 2b005a9 도 같은 글
#   (12-15 첫 판의 바탕은 0ae65fa · 함수 278 — 그 판의 운영 파일 다섯은 이름에 12-22 가 없는 것 · 이제 쓰지 않음)
BASE_REV = 'bd4e7e6'
BASE_SHA = '052e15d12f38a4f45e796eca4a15896a50ef621890d952077d879bcc2dc381a6'
BASE_FP = (291, 399, 9)
BASE_MD5 = 'b7b79b413e79b26c26c87633feeabee4'   # 12-21 02:22 운영에서 잰 몸통 md5(글에서 센 값과 같아야 함)
NEW_FN = ['lec__hw_sync']
REDEF = ['lec__feed']
EXTRA_GUARD = ['lec_feed_me', 'lec__jr_put', 'lec_journal_put', 'lec_journal_state']   # HW1 이 기대는 길(일지 올림 · 학생 읽기) · 다시 적지 않음
COLS = [('lec_journal', 'ck_at', 'timestamp with time zone'), ('lec_push_cfg', 'hw', 'boolean not null default true')]
# lec__hw_sync 설정(prosrc md5 에 안 잡힘 · 따로 봄)
CFG = "(select p.proconfig from pg_proc p where p.oid = to_regprocedure('public.lec__hw_sync(jsonb, timestamptz)')::oid)"
CFG_WANT = "array['search_path=public', 'plan_cache_mode=force_custom_plan', 'lock_timeout=2s']"
# cron: 등하원 알림 일(CK1 · HW1 은 안 건드림) · 새 일(HW1)
CK_JOB = 'his-ck-scan'
CK_CMD = 'select public.lec__ck_scan()'
HW_JOB = 'his-hw-sync'
HW_CMD = 'select public.lec__hw_sync()'
JOB_SCHED = '* * * * *'
NAMES = {'fp': 'hw1_1_운영지문_12-22.sql', 'dry': 'hw1_2_운영SQL_덧대기_시험실행_12-22.sql',
         'delta': 'hw1_3_운영SQL_덧대기_12-22.sql', 'post': 'hw1_4_넣은뒤_확인_12-22.sql', 'undo': 'hw1_되돌리기_12-22.sql'}
HEAD_AT = "--        cron his-hk-eve 가 매일 20:00 에 내일 수업인데 완료 안 한 과제가 있는 학생에게 한 번(일지 알림 대기열 · ref 'hk|')\n"   # HK1 머리 안내 셋째 줄 다음
HEAD_LINES = ('--   (HW1) ', '--        body.ck 의 등원 · 하원 다섯 칸만 고침')
TX_CHECK = ['do $hw1tx$ begin',
            "  if coalesce(current_setting('hw1.tx', true), '') <> '1' then",
            "    raise exception 'HW1_NOT_ONE_TX 통째로 한 번에 돌려야 함(아무것도 안 바꿈)';",
            '  end if;',
            'end $hw1tx$;']
RUN_NOTE = ('-- 실행: 편집기에서 아무것도 선택하지 않은 채(또는 Ctrl+A 로 전부 선택한 뒤) 통째로 실행 · 매분 점검(his-ck-scan)과 겹쳐도 됨(잠금 5초 기다림)\n'
            '--   psql 처럼 문장을 하나씩 확정하는 도구로 돌리지 말 것')
WHEN_NOTE = '-- 넣는 때: 시험 기간이 끝난 뒤(원장님 12-15 «A안으로 진행» · 12-22 새 바탕) · 학생 · 선생님이 거의 없는 때'
BIG_N = 2000          # 큰 가짜 자료: 학생 · 일지 줄 수(오늘 열쇠 2000 + 지난 날 열쇠 6000)
BIG_MS1, BIG_MS2, REAL_MS, FEED_MS = 4000, 1000, 1000, 300   # 시간 기준(ms): 처음 셈 · 다시 셈(같음 = 0줄) · 진짜 main 한 번 · 학생 읽기 한 번
GROW = 120            # 크기 기준: 한 줄 body 가 늘어나는 바이트 한도(in · out 글 + 칸 이름)


def _xq(inner, col, cast, none):
    return ("(case when to_regclass('cron.job') is null then %s\n"
            "             else (xpath('/table/row/%s/text()', query_to_xml(%s, false, false, '')))[1]::text%s end)" % (none, col, q(inner), cast))


def cron_n(job, extra=''):
    # 그 이름 일 수(pg_cron 없음 = -1)
    return _xq('select count(*) as n from cron.job where jobname = %s%s' % (q(job), extra), 'n', '::integer', '-1')


def cron_sig(job):
    # 그 이름 일의 jobid · 때 · 명령 · 켜짐(넣기 전 · 뒤 견주기용 · pg_cron 없음 / 일 없음 = 글)
    inner = ("select string_agg(jobid || ' · ' || schedule || ' · ' || command || ' · ' || active, ' | ' order by jobid) as c "
             "from cron.job where jobname = %s" % q(job))
    return "coalesce(%s, '(일 없음)')" % _xq(inner, 'c', '', "'(pg_cron 없음)'")


def cron_last(job):
    inner = ('select d.status || \' \' || to_char(d.start_time at time zone \'Asia/Seoul\', \'MM-DD HH24:MI\') as s '
             'from cron.job_run_details d join cron.job j on j.jobid = d.jobid where j.jobname = %s order by d.start_time desc limit 1' % q(job))
    return ("coalesce(case when to_regclass('cron.job_run_details') is null then null\n"
            "             else (xpath('/table/row/s/text()', query_to_xml(%s, false, false, '')))[1]::text end, '없음')" % q(inner))


# plpgsql 안: 그 이름 일의 jobid · 때 · 명령 · 켜짐 글을 변수에(pg_cron 없음 = '(pg_cron 없음)' · 일 없음 = '(일 없음)')
def sig_into(var, job, ind='  '):
    return [ind + "if to_regclass('cron.job') is null then",
            ind + "  %s := '(pg_cron 없음)';" % var,
            ind + 'else',
            ind + "  execute 'select coalesce(string_agg(jobid || '' · '' || schedule || '' · '' || command || '' · '' || active, '' | '' order by jobid), ''(일 없음)'') "
                  "from cron.job where jobname = $1' into %s using %s;" % (var, q(job)),
            ind + 'end if;']


def split_full(s):
    assert '\r' not in s and not s.startswith('\ufeff'), 'CR · BOM'
    assert s.count(HW1_MARK) == 1, 'HW1 표시 %d' % s.count(HW1_MARK)
    c = s.index(HW1_MARK)
    assert s[c - 2:c] == '\n\n'
    assert s.count(NOTIFY) == 1
    k = s.index(NOTIFY, c)
    sec = s[c:k]
    assert sec.endswith('$$;\n') and s[k - 1:k + 2] == '\n\nn', 'HW1 절 끝'
    return s[:c], sec


def sec_defs(sec):
    la = alive(sec)
    out = []
    for p, n, sg, b in funcs(sec):
        if n in la and sg in la[n] and (n, sg) not in [x[:2] for x in out]:
            out.append((n, sg, md5(la[n][sg])))
    return out


def fn_values(defs, indent='    '):
    return ',\n'.join('%s(%s, %s, %s, false, false)' % (indent, q(n), q('public.%s(%s)' % (n, sg)), q(h)) for n, sg, h in defs)


def col_values(indent='      '):
    return ',\n'.join('%s(%s, %s, %s)' % (indent, q(t), q(c), q(x)) for t, c, x in COLS)


def head_block(rows, base_tag):
    vals = ',\n'.join('      (%s, %s, %d, %s)' % (q(n), q('public.%s(%s)' % (n, sg)), c, q(h)) for n, sg, c, h in rows)
    return ['do $hw1base$',
            'declare',
            '  r     record;',
            '  v_md5 text;',
            '  v_n   integer;',
            '  v_cmd text;',
            '  v_sig text;',
            "  v_bad text := '';",
            'begin',
            "  perform set_config('lock_timeout', '5s', true);",
            "  perform set_config('hw1.tx', '1', true);",
            "  select count(*) into v_n from pg_proc p where p.pronamespace = 'public'::regnamespace and p.proname in (%s);" % ', '.join(q(n) for n in NEW_FN),
            '  if v_n <> 0 then',
            "    raise exception 'HW1_BASE_MISMATCH 이미 HW1 이 들어감(lec__hw_sync 있음) · 넣은 뒤 확인 = %s';" % NAMES['post'],
            '  end if;',
            "  if to_regclass('public.lec_journal') is null or to_regclass('public.lec_journal_rid') is null",
            "     or (select count(*) from public.lec_push_cfg where id = 1) <> 1 then",
            "    raise exception 'HW1_BASE_MISMATCH 일지 표 lec_journal · 색인 lec_journal_rid · 끄개 줄(lec_push_cfg id 1) 가운데 없는 것이 있음';",
            '  end if;',
            "  if exists (select 1 from pg_attribute a where a.attrelid = 'public.lec_journal'::regclass and a.attname = 'ck_at' and not a.attisdropped)",
            "     or exists (select 1 from pg_attribute a where a.attrelid = 'public.lec_push_cfg'::regclass and a.attname = 'hw' and not a.attisdropped) then",
            "    raise exception 'HW1_BASE_MISMATCH lec_journal.ck_at 또는 lec_push_cfg.hw 칸이 이미 있음(HW1 함수는 없는데)';",
            '  end if;',
            '  -- cron: 등하원 알림 일 his-ck-scan(CK1)은 HW1 이 건드리지 않음 · 명령이 CK1 글이 아니면 멈춤 · 지금 jobid · 때 · 명령 · 켜짐을',
            '  --   hw1.ck0 에 적어 두고 덧대기 끝 select 가 «그대로»인지 봄 · 새 일 his-hw-sync 가 이미 있으면 멈춤(HW1 함수 없이 일만 = 이상)',
            "  if to_regclass('cron.job') is not null then",
            "    execute 'select string_agg(command, '' | '') from cron.job where jobname = $1' into v_cmd using %s;" % q(CK_JOB),
            '    if v_cmd is not null and v_cmd <> %s then' % q(CK_CMD),
            "      raise exception 'HW1_BASE_MISMATCH cron 일 %s 명령이 CK1 글(%s)과 다름: %%', v_cmd;" % (CK_JOB, CK_CMD),
            '    end if;',
            "    execute 'select count(*)::int from cron.job where jobname = $1' into v_n using %s;" % q(HW_JOB),
            '    if v_n <> 0 then',
            "      raise exception 'HW1_BASE_MISMATCH cron 일 %s 가 이미 있음(HW1 함수는 없는데)';" % HW_JOB,
            '    end if;',
            '  end if;'] + sig_into('v_sig', CK_JOB) + [
            "  perform set_config('hw1.ck0', v_sig, true);",
            '  for r in select * from (values',
            vals,
            '    ) as t(nm, sig, n, want)',
            '  loop',
            '    select md5(p.prosrc) into v_md5 from pg_proc p where p.oid = to_regprocedure(r.sig)::oid;',
            "    select count(*) into v_n from pg_proc p where p.pronamespace = 'public'::regnamespace and p.proname = r.nm;",
            '    if v_md5 is null then',
            "      v_bad := v_bad || ' ' || r.nm || '(없음)';",
            '    elsif v_md5 <> r.want then',
            "      v_bad := v_bad || ' ' || r.nm || '(몸통 다름)';",
            '    elsif v_n <> r.n then',
            "      v_bad := v_bad || ' ' || r.nm || '(같은 이름 ' || v_n || ')';",
            '    end if;',
            '  end loop;',
            "  if v_bad <> '' then",
            "    raise exception 'HW1_BASE_MISMATCH: 운영 함수가 바탕(%s)과 다름:%%', v_bad;" % base_tag,
            '  end if;',
            '  -- 운영 지문 통째(hw1_1 과 같은 셈): 함수 수 · 몸통 md5 · 칸 · 정책이 바탕 그대로가 아니면 멈춤(그 사이 다른 판이 들어갔으면 바탕부터 다시)',
            '  select count(*),',
            '         ' + cdl.FN_AGG,
            '    into v_n, v_md5',
            "    from pg_proc p where p.pronamespace = 'public'::regnamespace and p.proname like 'lec%';",
            '  if v_n <> %d or v_md5 is distinct from %s then' % (BASE_FP[0], q(BASE_MD5)),
            "    raise exception 'HW1_BASE_MISMATCH 운영 지문이 바탕과 다름: lec 함수 %% · 몸통 md5 %% (바탕 %d · %s)', v_n, v_md5;" % (BASE_FP[0], BASE_MD5),
            '  end if;',
            '  select count(*) into v_n from pg_attribute a join pg_class t on t.oid = a.attrelid',
            "   where t.relnamespace = 'public'::regnamespace and t.relkind in ('r', 'p') and t.relname like 'lec%' and a.attnum > 0 and not a.attisdropped;",
            "  if v_n <> %d or (select count(*) from pg_policies x where x.schemaname = 'public' and x.tablename like 'lec%%') <> %d then" % (BASE_FP[1], BASE_FP[2]),
            "    raise exception 'HW1_BASE_MISMATCH 표 칸 · 정책 수가 바탕(%d · %d)과 다름: 칸 %%', v_n;" % (BASE_FP[1], BASE_FP[2]),
            '  end if;',
            'end',
            '$hw1base$;',
            ''] + TX_CHECK


def build_delta(sec, rows, base_tag):
    head = [
        '-- HW1(12-15) 하원을 찍으면 그날 성장일지의 하원 칸 운영 SQL 덧대기 · 바탕 = %s class-setup.sql(HK1 까지 들어간 운영 · 12-21 02:00 KST)' % base_tag,
        '-- 넣는 차례: 운영 지문(%s · select 만) → 시험 실행(%s · 끝에서 일부러 오류 = 통째로 되돌림) →' % (NAMES['fp'], NAMES['dry']),
        '--   «HW1_DRYRUN_OK … 오류 0 · 점검 실패 0 · HW1 넣은 뒤 확인 n/n · 되돌린 뒤 확인 n/n» 확인 → 원장님 «넣어» → 이 글 → %s(select 만) → 운영 지문 한 번 더' % NAMES['post'],
        WHEN_NOTE,
        RUN_NOTE,
        '-- 한 번에 통째로(begin · commit 없음 = 한 덩어리 · 중간에 오류가 나면 아무것도 안 남음 · 새 cron 일도 함께 없어짐) · 줄 끝 LF',
        '-- 글 = 머리 do 블록 + 한 거래 지킴 + class-setup.sql HW1 절 글자 그대로 + notify + 통과 select(_check/class_hw1_delta_check.py 가 만들고 검사)',
        '-- 머리 do 블록: HW1 이 다시 적거나 부르는 바탕 함수 %d개의 몸통 md5(md5(prosrc)) · 같은 이름 함수 수가 바탕과 다르거나, HW1 함수 · 칸 · cron 일' % len(rows),
        '--   his-hw-sync 가 이미 있거나, 운영 지문(lec 함수 ' + '%d · 몸통 md5 %s · 칸 %d · 정책 %d' % (BASE_FP[0], BASE_MD5, BASE_FP[1], BASE_FP[2]) + ')이 아니거나, 색인 lec_journal_rid · 끄개 줄이 없거나, cron 일 his-ck-scan 명령이 CK1 글과 다르면 HW1_BASE_MISMATCH 로 멈춤 ·',
        '--   잠금 기다림 한도 5초(55P03 = 통째 실패 · 다시 돌리면 됨) · 바로 다음 문장이 «한 거래» 표시를 봄(문장을 하나씩 보내면 HW1_NOT_ONE_TX)',
        '-- 바꾸는 것: 칸 둘(lec_journal.ck_at · lec_push_cfg.hw 켬) · 새 속 함수 lec__hw_sync · 학생 읽기 속 lec__feed 다시 적음(JN1 글 + 넷 줄) ·',
        '--   새 cron 일 his-hw-sync(매분 · select public.lec__hw_sync()) · 표 · 정책 · 트리거 · 표 권한 · 앱 없음',
        '--   등하원 알림 cron 일 his-ck-scan(CK1)은 건드리지 않음(jobid · 명령 그대로 = 끝 select «his-ck-scan 그대로(true)»)',
        '-- 넣은 뒤 끄기: update public.lec_push_cfg set hw = false where id = 1;(등하원 알림은 그대로) · 되돌리기 = %s(원장님 허락 뒤에만)' % NAMES['undo'],
        '']
    tail = [
        '',
        "notify pgrst, 'reload schema';",
        '',
        "select 'HW1 덧대기 끝' as \"결과\",",
        "       '스물여덟째 스스로 점검 통과' as \"점검\",",
        "       (select count(*) from pg_proc p where p.pronamespace = 'public'::regnamespace and p.proname = 'lec__hw_sync') as \"새 함수(1)\",",
        "       (select count(*) from pg_attribute a where a.attrelid in ('public.lec_journal'::regclass, 'public.lec_push_cfg'::regclass)",
        "           and a.attname in ('ck_at', 'hw') and not a.attisdropped) as \"새 칸(2)\",",
        "       (select c.hw from public.lec_push_cfg c where c.id = 1) as \"하원 칸 채우기 켬(true)\",",
        '       %s = current_setting(\'hw1.ck0\', true) as "his-ck-scan 그대로(true)",' % cron_sig(CK_JOB),
        '       %s as "his-hw-sync 일(1 · pg_cron 없음 -1)",' % cron_n(HW_JOB, ' and schedule = %s and command = %s and active' % (q(JOB_SCHED), q(HW_CMD))),
        "       has_function_privilege('anon', 'public.lec__hw_sync(jsonb, timestamptz)', 'execute') as \"anon 부름(false)\";",
        '']
    return '\n'.join(head + head_block(rows, base_tag) + ['', '']) + sec + '\n'.join(tail)


UNDO_CRON = ['do $hw1cron$',
             'declare',
             '  v_n  integer;',
             'begin',
             "  if to_regclass('cron.job') is null then",
             "    raise exception 'HW1_UNDO_CRON cron.job 이 안 보여 %s 일을 지울 수 없음 — 함수를 지우지 않고 멈춤(아무것도 안 바꿈)';" % HW_JOB,
             '  end if;',
             "  execute 'select count(*)::int from cron.job where jobname = $1' into v_n using %s;" % q(HW_JOB),
             '  if v_n > 0 then',
             "    execute 'select cron.unschedule(j.jobid) from cron.job j where j.jobname = $1' using %s;" % q(HW_JOB),
             "    execute 'select count(*)::int from cron.job where jobname = $1' into v_n using %s;" % q(HW_JOB),
             '    if v_n > 0 then',
             "      raise exception 'HW1_UNDO_CRON %s 일이 지워지지 않음 — 함수를 지우지 않고 멈춤(아무것도 안 바꿈)';" % HW_JOB,
             '    end if;',
             '  end if;',
             'end',
             '$hw1cron$;']


def build_undo(base, sec, base_tag):
    defs = sec_defs(sec)
    vals = ',\n'.join('      (%s, %s, %s)' % (q(n), q('public.%s(%s)' % (n, sg)), q(h)) for n, sg, h in defs)
    st = base.index('create or replace function public.lec__feed(')
    feed0 = base[st:base.index('\n$$;\n', st) + 4]
    assert base.count('create or replace function public.lec__feed(') == 1
    L = [
        '-- 원장님 허락 뒤에만 돌릴 것(메인이 «되돌려» 할 때만)',
        '-- HW1(12-15) 되돌리기 · HW1 덧대기를 넣은 운영을 HW1 전(%s = HK1 까지 들어간 운영)의 함수 · 칸 · cron 일로 돌림' % base_tag,
        '-- 한 번에 통째로(begin · commit 없음) · 줄 끝 LF',
        RUN_NOTE,
        '-- 먼저 시험: 시험 실행 글(%s)이 이 글을 그 안에서 한 번 돌려 봄(«되돌린 뒤 확인 n/n»)' % NAMES['dry'],
        '-- 머리 do 블록: HW1 함수 둘(lec__hw_sync · 다시 적은 lec__feed)의 몸통이 덧대기 것과 다르면(= HW1 판이 아님) HW1_UNDO_MISMATCH 로 멈춤 ·',
        '--   잠금 기다림 한도 5초 · 바로 다음 문장이 «한 거래» 표시를 봄(문장을 하나씩 따로 보내면 HW1_NOT_ONE_TX 로 멈춤)',
        '-- 하는 일(차례가 중요): 1) 새 cron 일 his-hw-sync 지움(지울 함수를 부르지 않게 먼저 · cron.job 이 안 보이거나 안 지워지면 HW1_UNDO_CRON 으로',
        '--   멈춤 = 함수 · 칸을 안 지움) · 2) lec__feed 를 JN1 글로(create or replace = 권한 그대로) · 3) lec__hw_sync 지움 ·',
        '--   4) 칸 둘 지움(lec_journal.ck_at · lec_push_cfg.hw) · 등하원 알림 cron 일 his-ck-scan(CK1)은 건드리지 않음',
        '-- 남는 것: HW1 이 이미 고친 일지 body.ck 의 등원 · 하원 값(그때 등하원 기록과 같은 값 · 선생님이 다시 저장하면 그 값으로) — 해 없음',
        '-- 글 = _check/class_hw1_delta_check.py 가 만듦',
        '',
        'do $hw1undo$',
        'declare',
        '  r     record;',
        '  v_md5 text;',
        "  v_bad text := '';",
        'begin',
        "  perform set_config('lock_timeout', '5s', true);",
        "  perform set_config('hw1.tx', '1', true);",
        '  for r in select * from (values',
        vals,
        '    ) as t(nm, sig, want)',
        '  loop',
        '    select md5(p.prosrc) into v_md5 from pg_proc p where p.oid = to_regprocedure(r.sig)::oid;',
        '    if v_md5 is null then',
        "      v_bad := v_bad || ' ' || r.nm || '(없음)';",
        '    elsif v_md5 <> r.want then',
        "      v_bad := v_bad || ' ' || r.nm || '(몸통 다름)';",
        '    end if;',
        '  end loop;',
        "  if v_bad <> '' then",
        "    raise exception 'HW1_UNDO_MISMATCH HW1 덧대기 판이 아님:%', v_bad;",
        '  end if;',
        'end',
        '$hw1undo$;',
        ''] + TX_CHECK + [
        '',
        '-- 1) 새 cron 일 his-hw-sync 지움(먼저)'] + UNDO_CRON + [
        '',
        '-- 2) lec__feed = JN1 글 그대로(바탕 %s)' % base_tag,
        feed0,
        '',
        '-- 3) HW1 새 함수',
        'drop function if exists public.lec__hw_sync(jsonb, timestamptz);',
        '',
        '-- 4) 칸 둘',
        'alter table public.lec_journal drop column if exists ck_at;',
        'alter table public.lec_push_cfg drop column if exists hw;',
        '',
        "notify pgrst, 'reload schema';",
        '',
        "select 'HW1 되돌림 끝' as \"결과\",",
        "       (select count(*) from pg_proc p where p.pronamespace = 'public'::regnamespace and p.proname = 'lec__hw_sync') as \"HW1 함수(0)\",",
        "       (select count(*) from pg_attribute a where a.attrelid in ('public.lec_journal'::regclass, 'public.lec_push_cfg'::regclass)",
        "           and a.attname in ('ck_at', 'hw') and not a.attisdropped) as \"HW1 칸(0)\",",
        '       %s as "his-hw-sync 일(0)",' % cron_n(HW_JOB),
        '       %s as "his-ck-scan(그대로)";' % cron_sig(CK_JOB),
        '']
    return '\n'.join(L), defs, feed0


POST_TOP = [
    '-- HW1(12-15) 넣은 뒤 확인 · select 만(함수를 부르지 않음) · 줄마다 «맞음» · 맨 위 줄 «모두 맞음» 이면 끝',
    '-- 하원 칸 채우기만 끄기(등하원 알림은 그대로): update public.lec_push_cfg set hw = false where id = 1;   다시 켜기 = set hw = true',
    "-- 오늘 고친 일지 줄 보기: select rid, cls, dk, body -> 'ck' as ck, upd_at, ck_at from public.lec_journal where ck_at > now() - interval '1 day' order by ck_at desc;",
    '-- (위 줄은 모두 주석 — 이 글을 돌려도 아무것도 안 바뀜 · «끄개 켬» 줄은 넣은 직후 확인용 · 끈 뒤에 돌리면 그 줄만 «안 맞음»이 맞음)',
    '-- 몸통 md5 = class-setup.sql HW1 절의 LF 글에서 기계로 뽑음(_check/class_hw1_delta_check.py) · 편집기가 CRLF 로 넣었으면 «몸통» 줄이 false',
    '-- 함수 권한: lec__hw_sync · lec__feed = 아무도(속 함수 · cron 은 postgres 로 부름 · 학생은 lec_feed_me 로만)',
    '-- cron 줄: 새 일 «his-hw-sync 한 줄 · 매분 · select public.lec__hw_sync() · 켜짐» = 1 이어야 맞음(pg_cron 이 없는 연습 DB 만 -1) ·',
    '--   등하원 알림 일 «his-ck-scan 한 줄 · 매분 · select public.lec__ck_scan() · 켜짐» = 1(HW1 은 안 건드림) — 그 줄 값의 jobid · 명령이',
    '--   넣기 전 운영 지문(hw1_1 · 12-22)의 «his-ck-scan» 칸과 글자까지 같아야 함 · 마지막 실행은 넣고 1분 뒤 둘 다 succeeded']


def build_post(sec):
    defs = sec_defs(sec)
    exact = ' and schedule = %s and command = %s and active' % (q(JOB_SCHED), q(HW_CMD))
    ck_exact = ' and schedule = %s and command = %s and active' % (q(JOB_SCHED), q(CK_CMD))
    L = POST_TOP + [
        'with fn(nm, sig, want, anon_x, auth_x) as (values',
        fn_values(defs),
        '), cl(tb, nm, x) as (values',
        col_values('    '),
        '), chk(o, item, ok, val) as (',
        "  select 1, '몸통 ' || fn.nm, coalesce(md5(p.prosrc) = fn.want and strpos(p.prosrc, chr(13)) = 0, false),",
        "         coalesce(md5(p.prosrc), '없음')",
        '    from fn left join pg_proc p on p.oid = to_regprocedure(fn.sig)::oid',
        '  union all',
        "  select 2, '함수 권한 ' || fn.nm,",
        "         coalesce(has_function_privilege('anon', to_regprocedure(fn.sig)::oid, 'execute') = fn.anon_x",
        "                  and has_function_privilege('authenticated', to_regprocedure(fn.sig)::oid, 'execute') = fn.auth_x, false),",
        "         format('anon %s · authenticated %s', has_function_privilege('anon', to_regprocedure(fn.sig)::oid, 'execute'),",
        "                has_function_privilege('authenticated', to_regprocedure(fn.sig)::oid, 'execute'))",
        '    from fn where to_regprocedure(fn.sig) is not null',
        '  union all',
        "  select 3, '같은 이름 수(1) ' || fn.nm, count(p.oid) = 1, count(p.oid)::text",
        "    from fn left join pg_proc p on p.pronamespace = 'public'::regnamespace and p.proname = fn.nm",
        '   group by fn.nm',
        '  union all',
        "  select 3, '설정 lec__hw_sync(search_path · force_custom_plan · lock_timeout 2s)',",
        "         coalesce(%s = %s, false)," % (CFG, CFG_WANT),
        "         coalesce(array_to_string(%s, ' · '), '없음')" % CFG,
        '  union all',
        "  select 4, '칸 ' || cl.tb || '.' || cl.nm,",
        "         coalesce(format_type(a.atttypid, a.atttypmod) || case when a.attnotnull then ' not null' else '' end",
        "                  || coalesce(' default ' || pg_get_expr(d.adbin, d.adrelid), '') = cl.x, false),",
        "         coalesce(format_type(a.atttypid, a.atttypmod) || case when a.attnotnull then ' not null' else '' end",
        "                  || coalesce(' default ' || pg_get_expr(d.adbin, d.adrelid), ''), '없음')",
        "    from cl left join pg_attribute a on a.attrelid = to_regclass('public.' || cl.tb) and a.attname = cl.nm and not a.attisdropped",
        '            left join pg_attrdef d on d.adrelid = a.attrelid and d.adnum = a.attnum',
        '  union all',
        "  select 5, '하원 칸 채우기 끄개 켬(넣은 직후)', coalesce((select c.hw from public.lec_push_cfg c where c.id = 1), false),",
        "         coalesce((select c.hw::text from public.lec_push_cfg c where c.id = 1), '없음')",
        '  union all',
        "  select 5, 'lec_journal 트리거 0(고친 줄이 알림을 만들지 않음)',",
        "         (select count(*) from pg_trigger t where t.tgrelid = 'public.lec_journal'::regclass and not t.tgisinternal) = 0,",
        "         (select count(*) from pg_trigger t where t.tgrelid = 'public.lec_journal'::regclass and not t.tgisinternal)::text",
        '  union all',
        "  select 6, 'cron 새 일 his-hw-sync 한 줄(* * * * * · select public.lec__hw_sync() · 켜짐)',",
        "         %s = 1 or (%s = -1 and to_regclass('cron.job') is null)," % (cron_n(HW_JOB, exact), cron_n(HW_JOB, exact)),
        "         %s::text || ' · ' || %s" % (cron_n(HW_JOB, exact), cron_sig(HW_JOB)),
        '  union all',
        "  select 6, 'cron 일 his-ck-scan 그대로(CK1 글 · 매분 · 켜짐 · jobid 는 넣기 전 지문과 같아야)',",
        "         %s = 1 or (%s = -1 and to_regclass('cron.job') is null)," % (cron_n(CK_JOB, ck_exact), cron_n(CK_JOB, ck_exact)),
        "         %s" % cron_sig(CK_JOB),
        '  union all',
        "  select 7, 'his-hw-sync 마지막 실행(적어 두기만 · 넣고 1분 뒤 succeeded)', true, %s" % cron_last(HW_JOB),
        '  union all',
        "  select 7, 'his-ck-scan 마지막 실행(적어 두기만 · 계속 succeeded)', true, %s" % cron_last(CK_JOB),
        '  union all',
        "  select 7, '하루 안 하원 칸을 고친 일지 줄(적어 두기만)', true,",
        "         (select count(*)::text from public.lec_journal j where j.ck_at > now() - interval '1 day')",
        '  union all',
        "  select 7, '등하원 알림 끄개 ck · 알림 mode(적어 두기만 · HW1 은 안 바꿈)', true,",
        "         coalesce((select 'ck ' || cf.ck::text || ' · mode ' || cf.mode from public.lec_push_cfg cf where cf.id = 1), '없음')",
        '  union all',
        "  select 8, '멈춘 거래(idle in transaction) 0', count(*) = 0, count(*)::text",
        "    from pg_stat_activity where state like 'idle in transaction%'",
        ')',
        "select 0 as \"차례\", case when bool_and(ok) then '모두 맞음' else '안 맞음 ' || count(*) filter (where not ok) end as \"항목\",",
        '       bool_and(ok) as "맞음", count(*)::text || \'줄\' as "값" from chk',
        'union all',
        'select o, item, ok, val from chk',
        'order by 1, 2;',
        '']
    return '\n'.join(L)


def build_fp(base, full, base_tag):
    bn, bh = cdl.fn_agg_py(base)
    an, ah = cdl.fn_agg_py(full)
    bc, bp = BASE_FP[1], BASE_FP[2]
    ac = bc + len(COLS)
    L = [
        '-- HW1(12-15) 운영 지문 · select 만(아무것도 안 바꿈) · 넣기 전 · 시험 실행 뒤 · 넣은 뒤 · 되돌린 뒤에 한 번씩 돌려 한 줄을 적어 둠',
        '--   지금 · 멈춘 거래 · 도는 거래(나 빼고) · lec% 함수 수와 몸통 md5 · lec% 표 칸 수 · lec% 정책 수와 md5 · lec% 표 권한 md5 ·',
        '--   HW1 칸 수 · cron 새 일 his-hw-sync 수 · 등하원 알림 일 his-ck-scan(jobid · 때 · 명령 · 켜짐) → «판정»',
        '-- 기대(글에서 기계로 셈 · 함수 = 이름 : 몸통 md5 · C 차례 · 칸 · 정책 수는 운영 기록 · 실행해 잰 값 아님):',
        '--   바탕(%s · 지금 운영)  함수 %d · 몸통 md5 %s · 칸 %d · 정책 %d · his-hw-sync 0' % (base_tag, bn, bh, bc, bp),
        '--   HW1 넣은 뒤     함수 %d · 몸통 md5 %s · 칸 %d · 정책 %d · his-hw-sync 1' % (an, ah, ac, bp),
        '--   HW1 되돌린 뒤 · 시험 실행 뒤 = 바탕 그대로(시험 실행은 통째로 되돌려짐 · cron 은 안 건드림)',
        '--   «his-ck-scan» 칸(jobid · %s · 켜짐)은 넣기 전 · 시험 실행 뒤 · 넣은 뒤 · 되돌린 뒤 모두 글자까지 같아야 함(HW1 은 이 일을 안 건드림)' % CK_CMD,
        '--   정책 md5 · 표 권한 md5 는 기대값 없음(넣기 전 · 넣은 뒤 값이 같아야 함 = HW1 은 표 · 정책 · 표 권한을 안 건드림)',
        '--   운영이 바탕과 다른 판이면 «다름» 이 맞음 — 그때는 넣지 말 것(덧대기 머리 블록도 같은 지문을 보고 HW1_BASE_MISMATCH 로 멈춤)',
        "select to_char(now() at time zone 'Asia/Seoul', 'YYYY-MM-DD HH24:MI:SS') as \"지금\",",
        "       (select count(*) from pg_stat_activity where state like 'idle in transaction%') as \"멈춘 거래\",",
        '       (select count(*) from pg_stat_activity',
        "         where state = 'active' and pid <> pg_backend_pid() and backend_type = 'client backend') as \"도는 거래\",",
        '       f.n as "lec 함수", f.h as "lec 함수 몸통 md5", c.n as "lec 표 칸", pl.n as "정책", pl.h as "정책 md5",',
        '       tp.h as "표 권한 md5", hc.n as "HW1 칸", cj.hn as "his-hw-sync", cj.c as "his-ck-scan",',
        "       case when f.n = %d and f.h = %s and c.n = %d and pl.n = %d and hc.n = 0 and cj.hn <= 0 then '바탕 그대로 = HW1 넣기 전(또는 되돌린 뒤)'" % (bn, q(bh), bc, bp),
        "            when f.n = %d and f.h = %s and c.n = %d and pl.n = %d and hc.n = 2 and cj.hn in (1, -1) then 'HW1 넣은 뒤 그대로'" % (an, q(ah), ac, bp),
        "            else format('다름: 함수 %%s(바탕 %d · 뒤 %d) · 칸 %%s(%d · %d) · 정책 %%s(%d) · HW1 칸 %%s · his-hw-sync %%s', f.n, c.n, pl.n, hc.n, cj.hn) end as \"판정\"" % (bn, an, bc, ac, bp),
        "  from (select count(*) as n,",
        '               ' + cdl.FN_AGG + ' as h',
        "          from pg_proc p where p.pronamespace = 'public'::regnamespace and p.proname like 'lec%') f,",
        '       (select count(*) as n from pg_attribute a join pg_class t on t.oid = a.attrelid',
        "         where t.relnamespace = 'public'::regnamespace and t.relkind in ('r', 'p') and t.relname like 'lec%'",
        '           and a.attnum > 0 and not a.attisdropped) c,',
        '       (select count(*) as n,',
        "               md5(coalesce(string_agg(x.tablename || '.' || x.policyname || ':' || x.cmd || ':' || x.roles::text || ':'",
        "                                       || coalesce(x.qual, '') || ':' || coalesce(x.with_check, ''), ','",
        '                                       order by x.tablename collate "C", x.policyname collate "C"), \'\')) as h',
        "          from pg_policies x where x.schemaname = 'public' and x.tablename like 'lec%') pl,",
        "       (select md5(coalesce(string_agg(g.table_name || ':' || g.grantee || ':' || g.privilege_type, ','",
        '                                       order by g.table_name collate "C", g.grantee collate "C", g.privilege_type collate "C"), \'\')) as h',
        '          from information_schema.role_table_grants g',
        "         where g.table_schema = 'public' and g.table_name like 'lec%' and g.grantee in ('anon', 'authenticated')) tp,",
        "       (select count(*) as n from pg_attribute a where a.attrelid in (to_regclass('public.lec_journal'), to_regclass('public.lec_push_cfg'))",
        "           and ((a.attrelid = to_regclass('public.lec_journal') and a.attname = 'ck_at') or (a.attrelid = to_regclass('public.lec_push_cfg') and a.attname = 'hw'))",
        '           and not a.attisdropped) hc,',
        '       (select %s as c, %s as hn) cj;' % (cron_sig(CK_JOB), cron_n(HW_JOB)),
        '']
    return '\n'.join(L), (bn, bh, bc, bp), (an, ah, ac, bp)


PROBE = ['-- ---- 시험 실행 표시: hw1.dry = 1(HW1 절의 cron do 블록이 새 일 his-hw-sync 를 만들지 않음 = cron 은 하나도 안 건드림 ·',
         '--   거래가 끝에서 되돌려지므로 이 설정도 함께 없어짐) · his-ck-scan 의 지금 jobid · 때 · 명령 · 켜짐을 hw1.cks 에 적어 둠(끝에서 견줌)',
         'do $hw1probe$',
         'declare',
         '  v_sig text;',
         'begin',
         "  perform set_config('hw1.dry', '1', false);"] + sig_into('v_sig', CK_JOB) + [
         "  perform set_config('hw1.cks', v_sig, false);",
         'end',
         '$hw1probe$;',
         '']

GATE = r'''do $olc1gate$
declare
  v_run  integer := coalesce(nullif(current_setting('olc1.run', true), ''), '0')::integer;
  v_fail integer := coalesce(nullif(current_setting('olc1.fail', true), ''), '0')::integer;
  v_ne   integer := coalesce(nullif(current_setting('olc1.ne', true), ''), '0')::integer;
  v_ok   boolean;
begin
  v_ok := v_run = 1 and v_fail = 0 and v_ne = 0
          and current_setting('olc1.hw1p', true) = '1' and current_setting('olc1.hw1b', true) = '1';
  raise exception '%', format(E'%s · OLC1_DRYRUN 함수 %s · 점검 %s · 오류 %s · 경고 %s · 점검 실행 %s · 점검 실패 %s%s%s%s\n요약: 함수 %s · 점검 %s/%s 통과 · 오류 %s · 경고 %s%s',
                              case when v_ok then 'HW1_DRYRUN_OK' else 'HW1_DRYRUN_FAIL' end,
                              current_setting('olc1.nf', true), current_setting('olc1.nt', true),
                              current_setting('olc1.ne', true), current_setting('olc1.nw', true),
                              v_run, v_fail,
                              coalesce(current_setting('olc1.st', true), ''),
                              coalesce(current_setting('olc1.msg', true), ''), coalesce(current_setting('olc1.wmsg', true), ''),
                              current_setting('olc1.nf', true), v_run - v_fail, current_setting('olc1.nt', true),
                              current_setting('olc1.ne', true), current_setting('olc1.nw', true),
                              coalesce(current_setting('olc1.hw1', true), ''));
end
$olc1gate$;'''


def post_do(defs):
    return [
        'do $hw1post$',
        'declare',
        '  r      record;',
        '  v_ok   integer := 0;',
        '  v_all  integer := 0;',
        "  v_bad  text := '';",
        '  v_b    boolean;',
        '  v_c    integer;',
        '  v_sig  text;',
        "  v_pms  numeric := round(extract(epoch from (clock_timestamp() - current_setting('olc1.t0')::timestamptz)) * 1000);",
        '  v_t0   timestamptz;',
        '  v_r    jsonb;',
        '  v_r1   jsonb;',
        '  v_r2   jsonb;',
        '  v_f    jsonb;',
        '  v_ms0  numeric;',
        '  v_ms1  numeric;',
        '  v_ms2  numeric;',
        '  v_ms3  numeric;',
        '  v_big  jsonb;',
        '  v_grow integer;',
        '  v_max  integer;',
        "  v_cls  text := 'c-dryrun-hw1';",
        "  v_now  timestamptz := timestamptz '2031-01-15 19:00:00+09';",
        "  v_at   timestamptz := now() - interval '2 hours';",
        'begin',
        '  -- 1) HW1 함수 %d개: 몸통 md5 · 권한(아무도) · 같은 이름 하나' % len(defs),
        '  for r in select * from (values',
        fn_values(defs, '      '),
        '    ) as t(nm, sig, want, ax, ux)',
        '  loop',
        '    v_all := v_all + 1;',
        '    if to_regprocedure(r.sig) is not null',
        '       and md5((select p.prosrc from pg_proc p where p.oid = to_regprocedure(r.sig)::oid)) = r.want',
        "       and has_function_privilege('anon', to_regprocedure(r.sig)::oid, 'execute') = r.ax",
        "       and has_function_privilege('authenticated', to_regprocedure(r.sig)::oid, 'execute') = r.ux",
        "       and (select count(*) from pg_proc p where p.pronamespace = 'public'::regnamespace and p.proname = r.nm) = 1 then",
        '      v_ok := v_ok + 1;',
        '    else',
        "      v_bad := v_bad || ' ' || r.nm;",
        '    end if;',
        '  end loop;',
        '  v_all := v_all + 1;',
        "  if %s = %s then v_ok := v_ok + 1;" % (CFG, CFG_WANT),
        "  else v_bad := v_bad || ' 설정'; end if;",
        '  -- 2) 칸 %d' % len(COLS),
        '  for r in select * from (values',
        col_values(),
        '    ) as t(tb, nm, x)',
        '  loop',
        '    v_all := v_all + 1;',
        '    v_b := null;',
        "    select format_type(a.atttypid, a.atttypmod) || case when a.attnotnull then ' not null' else '' end",
        "           || coalesce(' default ' || pg_get_expr(d.adbin, d.adrelid), '') = r.x into v_b",
        "      from pg_attribute a left join pg_attrdef d on d.adrelid = a.attrelid and d.adnum = a.attnum",
        "     where a.attrelid = to_regclass('public.' || r.tb) and a.attname = r.nm and not a.attisdropped;",
        "    if coalesce(v_b, false) then v_ok := v_ok + 1; else v_bad := v_bad || ' 칸 ' || r.tb || '.' || r.nm; end if;",
        '  end loop;',
        '  -- 3) cron: his-ck-scan = 시험 실행 앞(hw1.cks)과 글자까지 같음 · 새 일 his-hw-sync 없음(시험 실행은 hw1.dry = 1 이라 안 만듦)',
        '  v_all := v_all + 2;'] + sig_into('v_sig', CK_JOB) + [
        "  if v_sig = current_setting('hw1.cks', true) then v_ok := v_ok + 1; else v_bad := v_bad || ' his-ck-scan(' || v_sig || ')'; end if;",
        '  v_c := 0;',
        "  if to_regclass('cron.job') is not null then",
        "    execute 'select count(*)::int from cron.job where jobname = $1' into v_c using %s;" % q(HW_JOB),
        '  end if;',
        "  if v_c = 0 then v_ok := v_ok + 1; else v_bad := v_bad || ' his-hw-sync(' || v_c || ')'; end if;",
        '  -- 4) 진짜 main · 지금 시각으로 한 번 셈(오늘 고칠 줄이 있으면 고침 → 끝에서 통째로 되돌림 · 알림 줄 0) · ok true · 걸린 시간',
        '  v_all := v_all + 1;',
        '  v_c := (select count(*) from public.lec_msg_queue);',
        '  v_t0 := clock_timestamp();',
        '  v_r := public.lec__hw_sync();',
        '  v_ms0 := round(extract(epoch from (clock_timestamp() - v_t0)) * 1000);',
        "  if (v_r ->> 'ok') = 'true' and v_ms0 <= %d and (select count(*) from public.lec_msg_queue) = v_c then v_ok := v_ok + 1;" % REAL_MS,
        "  else v_bad := v_bad || ' 진짜셈(' || coalesce(v_r::text, 'null') || ' ' || v_ms0 || 'ms)'; end if;",
        '  -- 5) 큰 가짜 자료: 학생 %d명(가짜 반 하나 · 이름 «점검…») · 오늘(2031-01-15) 열쇠 %d + 지난 날 열쇠 %d · 하원 전 확정한 일지 %d줄(body 약 5KB) →' % (BIG_N, BIG_N, BIG_N * 3, BIG_N),
        '  --    처음 셈(%d줄 고침 · %dms 안) · 다시 셈(같음 = 0줄 · %dms 안) · 한 줄 늘어난 바이트 %d 안 · upd_at 그대로 · 대기열 그대로 ·' % (BIG_N, BIG_MS1, BIG_MS2, GROW),
        '  --    학생 읽기 한 번(p_after 한 시간 전 = 고친 줄 옴 · up 그대로 · %dms 안) — 모두 이 거래 안에서만(끝에서 되돌림)' % FEED_MS,
        '  v_all := v_all + 4;',
        '  insert into public.lec_journal (rid, nn, kind, k, cls, cn, dk, body, sent_at, upd_at, by_name)',
        "  select 'dryrun-hw1-' || g, public.lec__norm('점검' || g), 'd', public.lec__jr_k('d', v_cls, '2031-01-15'), v_cls, '점검반', '2031-01-15',",
        "         jsonb_build_object('date', '2031.01.15', 'attendance', '출석', 'comment', repeat('가', 1600),",
        "                            'ck', '{\"has\":true,\"in\":\"16:52\",\"out\":\"\",\"msg\":\"\",\"msgFg\":\"#6b6350\",\"tl\":true,\"hasOut\":false,\"hasMsg\":false}'::jsonb),",
        "         v_at, v_at, '점검'",
        '    from generate_series(1, %d) as g;' % BIG_N,
        "  v_big := jsonb_build_object('classes', jsonb_build_array(jsonb_build_object('id', v_cls, 'name', '점검반', 'students',",
        "             (select jsonb_agg(jsonb_build_object('id', 'dryrun-hw1-' || g, 'name', '점검' || g)) from generate_series(1, %d) as g)))," % BIG_N,
        "           'checkins', (select jsonb_object_agg('dryrun-hw1-' || g || '|' || d.d, jsonb_build_object('in', '16:52', 'out', '18:40', 't', 1))",
        "                          from generate_series(1, %d) as g cross join (values ('2031.01.15'), ('2031.01.14'), ('2031.01.13'), ('2031.01.12')) as d(d)));" % BIG_N,
        '  v_c := (select count(*) from public.lec_msg_queue);',
        '  v_t0 := clock_timestamp();',
        '  v_r1 := public.lec__hw_sync(v_big, v_now);',
        '  v_ms1 := round(extract(epoch from (clock_timestamp() - v_t0)) * 1000);',
        '  v_t0 := clock_timestamp();',
        '  v_r2 := public.lec__hw_sync(v_big, v_now);',
        '  v_ms2 := round(extract(epoch from (clock_timestamp() - v_t0)) * 1000);',
        "  select max(octet_length(j.body::text)), max(octet_length(j.body::text)) - min(octet_length(jsonb_set(j.body, '{ck}', '{\"has\":true,\"in\":\"16:52\",\"out\":\"\",\"msg\":\"\",\"msgFg\":\"#6b6350\",\"tl\":true,\"hasOut\":false,\"hasMsg\":false}'::jsonb)::text))",
        "    into v_max, v_grow from public.lec_journal j where j.rid like 'dryrun-hw1-%';",
        "  if (v_r1 ->> 'n')::int = %d and v_ms1 <= %d then v_ok := v_ok + 1; else v_bad := v_bad || ' 큰처음(' || coalesce(v_r1::text, 'null') || ' ' || v_ms1 || 'ms)'; end if;" % (BIG_N, BIG_MS1),
        "  if (v_r2 ->> 'n')::int = 0 and v_ms2 <= %d then v_ok := v_ok + 1; else v_bad := v_bad || ' 큰다시(' || coalesce(v_r2::text, 'null') || ' ' || v_ms2 || 'ms)'; end if;" % BIG_MS2,
        "  if v_grow between 1 and %d and v_max <= 32768 and (select count(*) from public.lec_msg_queue) = v_c" % GROW,
        "     and (select count(*) from public.lec_journal j where j.rid like 'dryrun-hw1-%' and j.upd_at = v_at and j.ck_at = now()",
        "            and j.body -> 'ck' ->> 'out' = '18:40') = %d then v_ok := v_ok + 1;" % BIG_N,
        "  else v_bad := v_bad || ' 크기(' || coalesce(v_grow, -1) || 'B · 큰 줄 ' || coalesce(v_max, -1) || 'B)'; end if;",
        '  v_t0 := clock_timestamp();',
        "  v_f := public.lec__feed(jsonb_build_object('classes', jsonb_build_array(jsonb_build_object('id', v_cls, 'name', '점검반', 'students', jsonb_build_array(jsonb_build_object('id', 'dryrun-hw1-7', 'name', '점검7'))))),",
        "                          'dryrun-hw1-7', public.lec__norm('점검7'), '{}', now() - interval '1 hour', 6, null, date '2031-01-15');",
        '  v_ms3 := round(extract(epoch from (clock_timestamp() - v_t0)) * 1000);',
        "  if jsonb_array_length(v_f -> 'j') = 1 and (v_f -> 'j' -> 0 ->> 'up')::timestamptz = v_at and v_f -> 'j' -> 0 -> 'body' -> 'ck' ->> 'out' = '18:40'",
        '     and v_ms3 <= %d then v_ok := v_ok + 1;' % FEED_MS,
        "  else v_bad := v_bad || ' 학생읽기(' || left(coalesce(v_f::text, 'null'), 120) || ' ' || v_ms3 || 'ms)'; end if;",
        "  perform set_config('olc1.hw1p', case when v_ok = v_all then '1' else '0' end, false);",
        "  perform set_config('olc1.hw1', format(' · HW1 넣은 뒤 확인 %s/%s%s · 덧대기+점검 %sms · 진짜 main 한 번 셈 %sms %s · 큰 자료 %s줄 처음 %sms · 다시 %sms · 한 줄 +%sB · 큰 줄 %sB · 학생 읽기 %sms',",
        "         v_ok, v_all, case when v_bad <> '' then ' 안 맞음:' || v_bad else '' end, v_pms, v_ms0, coalesce(v_r::text, '-'),",
        '         %d, v_ms1, v_ms2, v_grow, v_max, v_ms3), false);' % BIG_N,
        'end',
        '$hw1post$;']


def back_do(base_feed_md5):
    return ['do $hw1back$',
            'declare',
            '  v_ok  integer := 0;',
            '  v_all integer := 5;',
            "  v_bad text := '';",
            '  v_c   integer;',
            '  v_sig text;',
            'begin',
            '  -- 되돌린 뒤: HW1 새 함수 0 · 칸 둘 없음 · lec__feed = JN1 몸통 · 새 일 his-hw-sync 없음 · his-ck-scan = 시험 실행 앞(hw1.cks)과 같음',
            "  if (select count(*) from pg_proc p where p.pronamespace = 'public'::regnamespace and p.proname = 'lec__hw_sync') = 0 then v_ok := v_ok + 1;",
            "  else v_bad := v_bad || ' 함수남음'; end if;",
            "  if (select count(*) from pg_attribute a where a.attrelid in ('public.lec_journal'::regclass, 'public.lec_push_cfg'::regclass)",
            "        and a.attname in ('ck_at', 'hw') and not a.attisdropped) = 0 then v_ok := v_ok + 1;",
            "  else v_bad := v_bad || ' 칸남음'; end if;",
            "  if md5((select p.prosrc from pg_proc p where p.oid = to_regprocedure('public.lec__feed(jsonb, text, text, text[], timestamptz, int, jsonb, date)')::oid)) = %s"
            % q(base_feed_md5),
            "     and not has_function_privilege('anon', 'public.lec__feed(jsonb, text, text, text[], timestamptz, int, jsonb, date)', 'execute') then v_ok := v_ok + 1;",
            "  else v_bad := v_bad || ' lec__feed'; end if;",
            '  v_c := 0;',
            "  if to_regclass('cron.job') is not null then",
            "    execute 'select count(*)::int from cron.job where jobname = $1' into v_c using %s;" % q(HW_JOB),
            '  end if;',
            "  if v_c = 0 then v_ok := v_ok + 1; else v_bad := v_bad || ' his-hw-sync남음'; end if;"] + sig_into('v_sig', CK_JOB) + [
            "  if v_sig = current_setting('hw1.cks', true) then v_ok := v_ok + 1; else v_bad := v_bad || ' his-ck-scan(' || v_sig || ')'; end if;",
            "  perform set_config('olc1.hw1b', case when v_ok = v_all then '1' else '0' end, false);",
            "  perform set_config('olc1.hw1', coalesce(current_setting('olc1.hw1', true), '')",
            "    || format(' · 되돌린 뒤 확인 %s/%s%s', v_ok, v_all, case when v_bad <> '' then ' 안 맞음:' || v_bad else '' end), false);",
            'end',
            '$hw1back$;']


def build_dry(delta, undo, defs, base_feed_md5):
    lines = delta.split('\n')
    blocks = []
    i = 0
    while i < len(lines):
        if lines[i] == 'do $$':
            j = i + 1
            while lines[j] != '$$;':
                j += 1
            if 'LEC_SELFTEST_OK' in '\n'.join(lines[i + 1:j]):
                blocks.append((i, j))
            i = j + 1
        else:
            i += 1
    assert len(blocks) == 1, blocks
    out = ['-- OLC1 시험 실행(HW1 12-15): 덧대기 · 스물여덟째 스스로 점검 · 넣은 뒤 확인(진짜 main 한 번 셈 · 큰 가짜 자료 %d줄 시간 · 크기 · 학생 읽기) ·' % BIG_N,
           '--   plpgsql_check · 되돌리기 · 되돌린 뒤 확인을 차례로 실제로 돌리고, 끝에서 일부러 오류를 내어 통째로 되돌립니다.',
           '--   운영 DB에 남는 것이 없습니다(확장 설치 · 칸 둘 · 점검 줄 · 가짜 일지 줄 · 진짜 일지에 고친 하원 칸 포함 · cron 명령은 안 고침).',
           '--   알림은 나가지 않습니다(HW1 은 알림 줄을 만들지 않음 · 점검이 대기열이 그대로인지 셈).',
           WHEN_NOTE,
           RUN_NOTE + ' — 시험 실행도 덧대기와 같은 잠금을 끝까지 쥠',
           '-- 결과 = 빨간 오류 글 «HW1_DRYRUN_OK · OLC1_DRYRUN 함수 N · 점검 1 · 오류 0 · 경고 N · 점검 실행 1 · 점검 실패 0 … 요약: … ·',
           '--   HW1 넣은 뒤 확인 n/n · … · 되돌린 뒤 확인 5/5» (하나라도 어긋나면 머리가 HW1_DRYRUN_FAIL)',
           '-- 다른 빨간 글(HW1_BASE_MISMATCH · HW1_UNDO_MISMATCH · 그 밖)이면 그 글이 까닭 · 그때도 남는 것 없음',
           'create extension if not exists plpgsql_check with schema extensions;'] + cdl.T0 + PROBE
    prev = 0
    for k, (s0, e0) in enumerate(blocks, 1):
        out.extend(lines[prev:s0])
        body = lines[s0 + 1:e0]
        assert not any('$olc1' in b for b in body)
        out.append(cdl.ST_HEAD % k)
        out.extend(body)
        out.append('$olc1st$;')
        out.extend(x % k if '%d' in x else x for x in cdl.RUN)
        prev = e0 + 1
    out.extend(lines[prev:])
    res = '\n'.join(out)
    if not res.endswith('\n'):
        res += '\n'
    res += '\n'.join(['-- ---- 넣은 뒤 확인(시험 실행 안에서만)'] + post_do(defs) + [cdl.CHK, '', '-- ---- 되돌리기 글 그대로(%s)' % NAMES['undo'], ''])
    res += '\n' + undo
    res += '\n'.join(['-- ---- 되돌린 뒤 확인 · 끝에서 일부러 오류(요약)'] + back_do(base_feed_md5) + [GATE, ''])
    return res


BANNED = ['TODO', 'FIXME', 'XXX', 'eyJ', 'sk-', 'service_role_key', 'password', 'Claude', 'Anthropic']


def main():
    a = sys.argv[1:]
    write = '--write' in a
    if write:
        a.remove('--write')
    out_dir = os.environ.get('HIS_HW1_SQL', r'C:\Users\User\Desktop\C\5_도구_PC\_tools\hisbooks-mrg\sql')
    sql = os.path.join(REPO, 'class-setup.sql')
    base_rev = BASE_REV
    if '--out' in a:
        i = a.index('--out'); out_dir = a[i + 1]; del a[i:i + 2]
    if '--sql' in a:
        i = a.index('--sql'); sql = a[i + 1]; del a[i:i + 2]
    if '--base' in a:
        i = a.index('--base'); base_rev = a[i + 1]; del a[i:i + 2]
    bad = []
    full = r1.read(sql)
    base = subprocess.run(['git', '-C', REPO, 'show', base_rev + ':class-setup.sql'], capture_output=True, check=True).stdout.decode('utf-8')
    base_tag = 'main %s · %s' % (base_rev, sha(base)[:8])
    if sha(base) != BASE_SHA:
        bad.append('바탕 sha256 %s 가 운영과 같은 글(%s…)이 아님' % (sha(base)[:16], BASE_SHA[:16]))
    pre, sec = split_full(full)
    rows, redef, new_names = r1.guard_rows(base, sec)
    lb = alive(base)
    for n in EXTRA_GUARD:
        if n not in [x[0] for x in rows]:
            for sg in sorted(lb[n]):
                rows.append((n, sg, len(lb[n]), md5(lb[n][sg])))
    rows.sort()
    defs = sec_defs(sec)
    bfp = cdl.fn_agg_py(base)
    print('class-setup.sql sha256 %s · %d줄 · HW1 절 %d줄(%d~%d줄)' % (sha(full), full.count('\n'), sec.count('\n'),
                                                                 pre.count('\n') + 1, pre.count('\n') + sec.count('\n')))
    print('바탕 %s · 지문 %s · HW1 가 다시 정의 %s · 새 함수 %s' % (base_tag, bfp, redef, new_names))
    if bfp[0] != BASE_FP[0]:
        bad.append('바탕 함수 수 %s 가 %d 아님' % (bfp, BASE_FP[0]))
    if bfp[1] != BASE_MD5:
        bad.append('바탕 몸통 md5 %s 가 운영에서 잰 값(%s)이 아님' % (bfp[1], BASE_MD5))
    if sorted(redef) != sorted(REDEF) or sorted(new_names) != sorted(NEW_FN):
        bad.append('HW1 이 다시 정의 · 새로 만드는 함수가 정한 것(%s · %s)이 아님: %s · %s' % (REDEF, NEW_FN, redef, new_names))
    if sorted(n for n, sg, h in defs) != sorted(NEW_FN + REDEF):
        bad.append('HW1 절 정의 목록이 정한 둘이 아님: %s' % [d[0] for d in defs])
    if re.search(r'lec__ck_scan\s*\(', re.sub(r'(?m)--.*$', '', sec)):
        bad.append('HW1 절이 lec__ck_scan(CK1)을 부르거나 다시 적음')
    if '\\' in sec:
        bad.append('HW1 절에 백슬래시')
    # lec__feed 다시 정의 = 바탕 글 + 넷 줄 · 몸통 md5 · 그 밖 함수 몸통 모두 바탕 그대로
    la = alive(full)
    for n in lb:
        for sg in lb[n]:
            if n in REDEF:
                continue
            if n not in la or sg not in la[n] or la[n][sg] != lb[n][sg]:
                bad.append('HW1 이 바꾸지 않을 함수가 바뀜: %s(%s)' % (n, sg))
    # 새 class-setup.sql = 바탕 + 머리 안내 둘 + 27/27 둘 + HW1 절
    if base.count(HEAD_AT) != 1:
        bad.append('바탕 머리 안내 자리(HK1 셋째 줄)를 못 찾음')
    head_add = ''.join(l + '\n' for l in full.split('\n') if l.startswith(HEAD_LINES))
    if head_add.count('\n') != 2:
        bad.append('머리 안내 HW1 줄이 둘이 아님')
    e = base.replace(HEAD_AT, HEAD_AT + head_add, 1)
    lines = e.split('\n')
    lines[6] = lines[6].replace('점검 27/27 통과', '점검 28/28 통과', 1)
    e = '\n'.join(lines)
    k = e.index(NOTIFY)
    e = e[:k + 1] + sec + e[k:].replace("'점검 27/27 통과' as \"점검\",", "'점검 28/28 통과' as \"점검\",", 1)
    if full != e:
        n0 = next((i for i in range(min(len(full), len(e))) if full[i] != e[i]), -1)
        bad.append('class-setup.sql 이 바탕 + 정한 것(머리 안내 둘 · 27/27 둘 · HW1 절)과 다름(글자 %d 근처)' % n0)
    delta = build_delta(sec, rows, base_tag)
    undo, _, feed0 = build_undo(base, sec, base_tag)
    base_feed_md5 = md5(lb['lec__feed'][sorted(lb['lec__feed'])[0]])
    post = build_post(sec)
    fp, fpb, fpa = build_fp(base, full, base_tag)
    dry = build_dry(delta, undo, defs, base_feed_md5)
    texts = {'fp': fp, 'dry': dry, 'delta': delta, 'post': post, 'undo': undo}
    for k_, t in texts.items():
        if '\r' in t or t.startswith('\ufeff'):
            bad.append(k_ + ' CR · BOM')
        if re.search(r'^\s*(begin|commit|rollback)\s*;', t, re.M | re.I):
            bad.append(k_ + ' 에 begin · commit · rollback 문장')
        for w in BANNED:
            if w in t:
                bad.append('%s 에 금지어 %s' % (k_, w))
        if re.search(r'net\.http|pg_net', t):
            bad.append('%s 에 바깥 요청' % k_)
    if write:
        for k_, t in texts.items():
            with io.open(os.path.join(out_dir, NAMES[k_]), 'w', encoding='utf-8', newline='') as f:
                f.write(t)
    got = {}
    for k_ in texts:
        p = os.path.join(out_dir, NAMES[k_])
        got[k_] = r1.read(p) if os.path.exists(p) else None
        if got[k_] != texts[k_]:
            bad.append('%s 파일이 만들 글과 다름' % NAMES[k_])
    dt = got['delta'] or ''
    i = dt.find(HW1_MARK)
    j = dt.find(NOTIFY, i)
    if i < 0 or j < 0 or dt[i:j] != sec:
        bad.append('덧대기의 HW1 절이 class-setup.sql HW1 절과 글자 단위로 다름')
    hd = dt[:i]
    gm = re.findall(r"^      \('(\w+)', 'public\.\w+\(([^']*)\)', (\d+), '([0-9a-f]{32})'\)", hd, re.M)
    if [(n, sg, int(c), h) for n, sg, c, h in gm] != rows:
        bad.append('덧대기 머리 md5 표가 다시 뽑은 값과 다름')
    if hd.count(BASE_MD5) < 2 or 'v_n <> %d or v_md5' % BASE_FP[0] not in hd:
        bad.append('덧대기 머리가 운영 지문(함수 수 · 몸통 md5)을 견주지 않음')
    if 'HW1_BASE_MISMATCH' not in hd or 'HW1_NOT_ONE_TX' not in hd:
        bad.append('덧대기 머리에 HW1_BASE_MISMATCH · HW1_NOT_ONE_TX 없음')
    for k_ in ('post', 'fp'):
        t = got[k_] or ''
        if 'select' not in t or re.search(r'^\s*(insert|update|delete|alter|create|drop|grant|revoke|do|notify|set|truncate)\b', t, re.M | re.I) \
                or re.search(r'public\.lec_\w*\(', re.sub(r'(?m)--.*$', '', re.sub(r"'(?:[^']|'')*'", "''", t))):
            bad.append(NAMES[k_] + ' 에 select 아닌 문장이나 함수 부름')
    ut = got['undo'] or ''
    if not ut.startswith('-- 원장님 허락 뒤에만'):
        bad.append('되돌리기 머리에 «원장님 허락 뒤에만» 없음')
    if re.findall(r'^drop function if exists public\.(\w+)\(', ut, re.M) != ['lec__hw_sync']:
        bad.append('되돌리기: 지우는 함수가 lec__hw_sync 하나가 아님')
    _un = ut.find("execute 'select cron.unschedule(j.jobid) from cron.job j where j.jobname = $1' using %s;" % q(HW_JOB))
    if ut.count(feed0) != 1 or ut.find(feed0) > ut.find('drop function if exists public.lec__hw_sync(') \
            or not (0 < _un < ut.find(feed0)) or ut.find('drop column if exists ck_at') < ut.find('drop function if exists public.lec__hw_sync('):
        bad.append('되돌리기 차례(his-hw-sync 지움 → lec__feed JN1 글 → 함수 → 칸)가 아님')
    if 'cron.schedule(' in ut or ut.count('cron.unschedule') != 1 or ut.count("raise exception 'HW1_UNDO_CRON") != 2:
        bad.append('되돌리기 cron: 새 일 his-hw-sync 지움 하나 · 안 보이면 멈춤이 아님(또는 cron 일을 만듦)')
    # his-ck-scan 은 다섯 파일 어디서도 바꾸지 않음(이름은 select · 견줌에만)
    for k_, t in texts.items():
        for m in re.finditer(r'cron\.(un)?schedule\b[^\n]*', t):
            if CK_JOB in m.group(0):
                bad.append('%s 이 his-ck-scan 을 schedule · unschedule 함' % NAMES[k_])
        if re.search(r'(?i)update\s+cron\.job|cron\.alter_job', t):
            bad.append('%s 이 cron 일을 고침' % NAMES[k_])
    for k_ in ('delta', 'dry'):
        if (got[k_] or '').count('cron.schedule(') != 1:
            bad.append('%s 의 cron.schedule 이 HW1 절 하나가 아님' % NAMES[k_])
    if re.search(r'(?im)^\s*(drop (table|trigger)|update|delete|insert)\b', ut) or len(re.findall(r'(?im)^alter table\b', ut)) != 2:
        bad.append('되돌리기가 칸 둘 말고 다른 표를 바꾸거나 줄을 고침')
    dr = got['dry'] or ''
    if dr.count(undo) != 1 or dr.count('pg_temp.olc1_selftest_1()') != 2 or 'HW1_DRYRUN_OK' not in dr or "set_config('hw1.dry', '1', false)" not in dr:
        bad.append('시험 실행 안에 되돌리기 글 · 점검 부름이 한 번씩이 아니거나 HW1_DRYRUN_OK · hw1.dry 없음')
    if not dr.rstrip().endswith('$olc1gate$;'):
        bad.append('시험 실행 끝이 일부러 오류 블록이 아님')
    if dr.find("set_config('hw1.dry', '1', false)") > dr.find(HW1_MARK):
        bad.append('시험 실행: hw1.dry 표시가 HW1 절 뒤에 있음(새 cron 일을 만듦)')
    print('머리 md5 표 %d줄:' % len(rows))
    for n, sg, c, h in rows:
        print('  %-22s %-58s 같은이름 %d  %s' % (n, '(' + sg + ')', c, h))
    for n, sg, h in defs:
        print('  HW1 함수 %-20s (%s) %s' % (n, sg, h))
    for k_ in texts:
        t = got[k_] or ''
        print('%-40s sha256 %s · %d줄 · CR %d · BOM %d' % (NAMES[k_], sha(t), t.count('\n'), t.count('\r'), int(t.startswith('\ufeff'))))
    print('운영 지문 기대: 바탕 함수 %d · 칸 %d · 정책 %d → HW1 뒤 함수 %d · 칸 %d · 정책 %d · 몸통 md5 %s' % (fpb[0], fpb[2], fpb[3], fpa[0], fpa[2], fpa[3], fpa[1]))
    for b in bad:
        print('  문제: ' + b)
    print('HW1 덧대기 검사 문제 %d' % len(bad))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
