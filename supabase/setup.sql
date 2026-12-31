-- ─────────────────────────────────────────────────────────────
-- HIS 미등원 자동 알림톡 — DB 셋업 (Supabase SQL Editor에서 실행)
-- ─────────────────────────────────────────────────────────────

-- 1) 중복방지 테이블: 한 학생당 하루 1회만 발송 (alert_key = 'studentId|YYYY.MM.DD')
create table if not exists public.noshow_alerts (
  alert_key text primary key,
  sent_at   timestamptz default now()
);

-- 2) 자동 트리거에 필요한 확장
create extension if not exists pg_cron;
create extension if not exists pg_net;

-- 3) 매분 돌고, DB 가 «지금 볼 때»라고 할 때만 함수를 부름(수업 시작 1 ~ 3분 뒤 · 방금 등원 · 수업 중 10분마다 = lec__ns_go)
--    ⚠️ class-setup.sql 을 먼저 실행해 두어야 합니다(lec__ns_go 가 그 파일에 있음).
--    ⚠️ 아래 <SERVICE_ROLE_KEY> 만 실제 값으로 바꿔서 실행하세요.
--    (service_role 키 = Supabase 대시보드 → Project Settings → API → service_role.
--     이 SQL은 대시보드 SQL Editor에서만 실행하고, 실제 키는 저장소/채팅에 올리지 마세요.)
--    프로젝트 주소(vcfhttzbzgtszpuahibe)는 이미 채워져 있습니다.
select cron.schedule(
  'his-noshow-alert',
  '* * * * *',
  $$
  select net.http_post(
    url     := 'https://vcfhttzbzgtszpuahibe.supabase.co/functions/v1/noshow-alert',
    headers := jsonb_build_object(
                 'x-region',      'ap-northeast-2',
                 'Authorization', 'Bearer <SERVICE_ROLE_KEY>',
                 'Content-Type',  'application/json'),
    body    := '{}'::jsonb, timeout_milliseconds := 30000) where public.lec__ns_go();
  $$
);

-- (참고) 스케줄 해제:  select cron.unschedule('his-noshow-alert');
-- (참고) 오래된 발송기록 정리(선택, 30일):
--   delete from public.noshow_alerts where sent_at < now() - interval '30 days';
