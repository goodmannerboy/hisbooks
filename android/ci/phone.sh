#!/usr/bin/env bash
# 가상 폰 시험. 쓰기: phone.sh <앱 파일 칸> <결과 칸>   (폰은 이미 켜져 있어야 함)
# 하나가 틀려도 끝까지 가고, 결과는 result.txt 에 통과 · 실패 · 확인 으로 적음.
set -u
APKS=$1
OUT=$2
HERE=$(cd "$(dirname "$0")" && pwd)
PKG=io.github.goodmannerboy.hisclass
H=https://goodmannerboy.github.io/hisbooks/
DEMO="${H}class.html?demo=1"
mkdir -p "$OUT"
: > "$OUT/result.txt"

ok()  { echo "통과 · $*" | tee -a "$OUT/result.txt"; }
bad() { echo "실패 · $*" | tee -a "$OUT/result.txt"; }
see() { echo "확인 · $*" | tee -a "$OUT/result.txt"; }
sh_() { timeout 60 adb shell "$@" < /dev/null; }
look() { timeout 90 python3 "$HERE/look.py" "$@"; }

shot() { echo "$1 $(look shot "$OUT/$1.png" 2>&1 | tail -1)" | tee -a "$OUT/shots.txt"; }
# 찍은 그림의 값 하나(white · top · mid · light)
val() { grep "^$1 " "$OUT/shots.txt" | tail -1 | grep -oE "$2=[^ ]+" | cut -d= -f2; }
bright() { awk -v v="$(val "$1" light)" 'BEGIN { exit !(v > 0.6) }'; }
# 쪽이 그려졌는가(흰 바닥이 거의 없음)
drawn() { awk -v v="$(val "$1" white)" 'BEGIN { exit !(v != "" && v < 0.3) }'; }
# 시계 줄이 새 첫 화면의 머리와 같은 초록(#1A6646 둘레)인가
green() {
  local h
  h=$(val "$1" top); h=${h#\#}
  [ ${#h} = 6 ] && [ $((16#${h:0:2})) -lt 60 ] && [ $((16#${h:2:2})) -gt 80 ] && [ $((16#${h:2:2})) -lt 125 ] && [ $((16#${h:4:2})) -lt 95 ]
}
screen() { sh_ 'uiautomator dump /sdcard/u.xml > /dev/null 2>&1 && cat /sdcard/u.xml'; }
ours() { sh_ dumpsys activity activities | look task "$PKG"; }
tasks() { sh_ dumpsys activity activities | tr -d '\r' | grep -E '\* Task\{' | grep -E "A=([0-9]+:)?$PKG( |\}|\$)" | grep -oE '#[0-9]+' | sort -u | grep -c .; }
# 앱이 붙이는 app=1 은 웹이 지우기도 하므로, 견줄 때는 늘 뺀 주소로 봄
urls() { look urls 2> /dev/null | sed -E 's/([?&])app=1(&|#|$)/\1\2/; s/([?&])&/\1/; s/[?&](#|$)/\1/'; }

icon() { sh_ "am start -n $PKG/.StartActivity -a android.intent.action.MAIN -c android.intent.category.LAUNCHER -f 0x10200000"; }
link() { sh_ "am start -n $PKG/.StartActivity -a android.intent.action.VIEW -c android.intent.category.BROWSABLE -f 0x10000000 -d '$1'"; }
stop() { sh_ "am force-stop $PKG"; sh_ 'am force-stop com.android.chrome'; sleep 2; }
opens() { sh_ 'logcat -d -v brief -s HisClass:I' | grep -c 'open kind=' ; }
front() { sh_ dumpsys activity activities | tr -d '\r' | grep -E 'topResumedActivity=|ResumedActivity:' | head -1 | sed 's/^ *//'; }
last_open() { sh_ 'logcat -d -v brief -s HisClass:I' | grep -o 'open kind=.*' | tail -1 | tr -d '\r'; }

# 앞에 나온 화면이 무엇인지 한마디로
where() {
  local f
  f=$(front)
  case "$f" in
    *com.android.chrome/*)
      if ours | grep -q '^com.android.chrome/'; then echo '앞 화면 = 우리 일감 안의 크롬'; else echo '앞 화면 = 우리 일감 밖의 크롬'; fi ;;
    *"$PKG/"*) echo "앞 화면 = 우리 앱 화면 ($f)" ;;
    *permissioncontroller*) echo '앞 화면 = 허락 창이 그대로 있음' ;;
    *[lL]auncher*) echo '앞 화면 = 폰 첫 화면' ;;
    *) echo "앞 화면 = 다른 것 (${f:-못 읽음})" ;;
  esac
}
pid() { sh_ pidof "$1" | tr -d '\r'; }
# 크롬에 열린 것 그대로(app=1 도 안 뺌)
raw_list() {
  local l
  if l=$(look list 2> /dev/null); then echo "${l:-열린 쪽 없음}"; else echo '크롬이 답하지 않음'; fi
}
# 알림 허락을 누른 뒤의 모습을 그림과 after.txt 로. 첫 값 = 그림 이름
after() {
  local t=$((SECONDS - tapped))
  shot "$1"
  {
    echo "[$1 · 허락 뒤 ${t}초]"
    where
    front
    echo "크롬 번호 $(pid com.android.chrome) (누르기 전 $chrome_pid) · 우리 앱 번호 $(pid "$PKG") (누르기 전 $our_pid) · 앱이 연 횟수 $(opens) (누르기 전 $opened)"
    echo '-- 크롬에 열린 것'
    raw_list
    echo '-- 우리 일감 안 화면'
    ours
    echo
  } >> "$OUT/after.txt" 2>&1
}
# 그 주소 조각이 든 쪽에서 시험 알림을 띄움
notify() {
  look eval "$1" "(async()=>{const r=await navigator.serviceWorker.register('class-sw.js',{scope:'./class.html'});for(let i=0;i<40&&!r.active;i++)await new Promise(f=>setTimeout(f,250));await r.showNotification('시험 알림',{body:'가상 폰에서 띄움',icon:'app-icon-192.png',badge:'class-badge.png'});return Notification.permission})()" press 2>&1 | tail -1
}

# 그 주소(정규식)가 크롬에 열려 다 그려질 때까지. 둘째 값 = 기다릴 초
page() {
  local end=$((SECONDS + $2))
  while [ $SECONDS -lt $end ]; do
    if urls | grep -qE "$1"; then
      sleep 6
      return 0
    fi
    sleep 1
  done
  return 1
}

in_our_task() {
  local list
  list=$(ours)
  printf '%s\n%s\n\n' "[$1]" "$list" >> "$OUT/task.txt"
  if echo "$list" | grep -q '^com.android.chrome/'; then
    ok "$1: 우리 앱 일감 안에서 크롬이 그림"
  else
    bad "$1: 우리 앱 일감 안에 크롬 화면이 없음 ($(echo "$list" | tr '\n' ' '))"
  fi
}

no_bar() {
  local xml
  xml=$(screen)
  if ! echo "$xml" | grep -q 'com.android.chrome'; then
    see "$1: 화면 글을 못 읽음 → 주소 줄은 $2.png 로 볼 것"
  elif [ "$(echo "$xml" | look bar)" = no ]; then
    ok "$1: 주소 줄이 없음"
  else
    bad "$1: 주소 줄이 보임 ($2.png)"
  fi
}

crash() {
  sh_ 'logcat -d -b crash,main -v brief' > "$OUT/log-$1.txt" 2>&1
  if grep -A3 'FATAL EXCEPTION' "$OUT/log-$1.txt" | grep -q "Process: $PKG"; then
    bad "$1: 앱이 죽음 (log-$1.txt)"
  else
    ok "$1: 앱이 죽지 않음"
  fi
  grep -E "HisClass|TWA|Twa|$PKG|FATAL|AndroidRuntime|DEBUG" "$OUT/log-$1.txt" | tail -2000 > "$OUT/log-$1.tmp"
  mv "$OUT/log-$1.tmp" "$OUT/log-$1.txt"
}

# ---------------------------------------------------------------- 준비
{
  echo "android $(sh_ getprop ro.build.version.release) · api $(sh_ getprop ro.build.version.sdk)"
  sh_ dumpsys package com.android.chrome | grep -m1 versionName
} | tr -d '\r' | tee "$OUT/phone.txt"
if ! sh_ pm path com.android.chrome | grep -q package:; then
  bad '이 가상 폰에 크롬이 없음'
  exit 1
fi

printf '%s\n' "chrome --disable-fre --no-first-run --no-default-browser-check --disable-digital-asset-link-verification-for-url=https://goodmannerboy.github.io --host-resolver-rules=\"MAP *.supabase.co ~NOTFOUND\"" > "$OUT/chrome-command-line.txt"
adb push "$OUT/chrome-command-line.txt" /data/local/tmp/chrome-command-line
sh_ chmod 644 /data/local/tmp/chrome-command-line
sh_ am set-debug-app --persistent com.android.chrome
sh_ am force-stop com.android.chrome
sh_ settings put global window_animation_scale 1
sh_ settings put system accelerometer_rotation 0
sh_ settings put secure immersive_mode_confirmations confirmed
sh_ svc power stayon true
sh_ wm dismiss-keyguard
sh_ cmd uimode night no

# 크롬을 빈 쪽으로 한 번 켜 둠(첫 준비가 느림) · 안쪽을 볼 길도 냄
sh_ "am start -n com.android.chrome/com.google.android.apps.chrome.Main -a android.intent.action.VIEW -d about:blank"
sleep 20
shot 0-chrome
adb forward tcp:9222 localabstract:chrome_devtools_remote
urls > "$OUT/urls.txt" || true
sh_ am force-stop com.android.chrome

if adb install -r "$APKS/app-debug.apk"; then ok '설치됨'; else bad '설치 안 됨'; exit 1; fi

# ---------------------------------------------------------------- 어떤 주소를 받는지
sh_ "pm set-app-links-user-selection --user 0 --package $PKG true goodmannerboy.github.io"
takes() {
  sh_ "cmd package query-activities --brief --components -a android.intent.action.VIEW -c android.intent.category.BROWSABLE -p $PKG -d '$1'" | grep -q "$PKG/"
}
for u in "${H}class.html" "${H}class.html?n=1#v=x" "${H}class-app.html?c=0123456789abcdef0123456789abcdef&w=s"; do
  if takes "$u"; then ok "받는 주소: $u"; else bad "받아야 하는데 안 받음: $u"; fi
done
for u in "$H" "${H}class-admin.html" "${H}home.html" "http://goodmannerboy.github.io/hisbooks/class.html" "https://goodmannerboy.github.io/" "https://example.com/hisbooks/class.html"; do
  if takes "$u"; then bad "받으면 안 되는데 받음: $u"; else ok "안 받는 주소: $u"; fi
done

# ---------------------------------------------------------------- 처음 켬(이 폰에는 넘겨 준 글이 없음)
# 홈 단추가 늦게 처리되면 방금 켠 앱이 뒤로 가므로 잠깐 기다림
sh_ input keyevent KEYCODE_HOME
sleep 4
adb logcat -c
icon
for i in 1 2 3 4 5 6; do shot "1-first-$i"; done
page '/class\.html(#.*)?$' 60 || see '처음 켬: 크롬 안쪽 주소를 60초 안에 못 봄'
shot 1-first-end
o=$(last_open)
w=$(echo "$o" | sed -n 's/.*waited=\([0-9]*\).*/\1/p')
if [ -z "$w" ]; then
  bad "처음 켬: 앱이 열기까지 가지 못함 (앞 화면 $(front))"
  sh_ 'logcat -d -b events,system,main -v threadtime' | grep -E ' wm_|ActivityTaskManager|HisClass' | tail -400 > "$OUT/log-first.txt"
elif [ "$w" -le 2900 ]; then
  ok "처음 켬: $o ms"
else
  bad "처음 켬: 너무 오래 기다림 ($o ms)"
fi
in_our_task '처음 켬'
no_bar '처음 켬' 1-first-end
if grep -E '^1-first-[1-6] ' "$OUT/shots.txt" | grep -qE 'white=(0\.[89]|1\.)'; then
  see '처음 켬: 흰 화면에 가까운 그림이 있음 (1-first-*.png)'
else
  ok '처음 켬: 찍은 그림에 흰 화면이 없음'
fi

# 스토어가 답을 못 주면 세 번까지만 읽어 봄
if echo "$o" | grep -q 'kind=missed'; then
  kinds=missed
  for i in 2 3 4; do
    stop
    icon
    sleep 9
    kinds="$kinds $(last_open | sed 's/.*kind=\([a-z]*\).*/\1/')"
  done
  if [ "$kinds" = 'missed missed missed plain' ]; then
    ok '스토어가 답을 못 줘도 열리고, 세 번 뒤에는 안 기다림'
  else
    bad "세 번까지만 읽기가 어긋남 ($kinds)"
  fi
else
  see "스토어가 답을 준 폰임 ($o)"
fi

# ---------------------------------------------------------------- 밝은 화면
stop
link "$DEMO"
if page 'demo=1(#.*)?$' 60; then ok '밝은 화면: 체험 쪽이 열림'; else bad '밝은 화면: 체험 쪽이 안 열림'; fi
shot 2-light
in_our_task '밝은 화면'
no_bar '밝은 화면' 2-light
m=$(look eval 'demo=1' "matchMedia('(display-mode: standalone)').matches" 2>&1 | tail -1)
if [ "$m" = true ]; then ok '웹이 앱으로 열린 줄 앎(standalone)'; else bad "웹이 앱으로 열린 줄 모름 ($m)"; fi
# 웹이 앱 안인 줄 아는 길은 둘 = 앱이 붙인 app=1(으뜸) · 처음 연 쪽(덤 · 크롬이 비워 보낼 때가 있음 · 12-29 안드로이드 14)
r=$(look eval 'demo=1' 'document.referrer' 2>&1 | tail -1)
m="$(look urls 2> /dev/null | grep 'demo=1') $(look eval 'demo=1' "performance.getEntriesByType('navigation')[0].name" 2>&1 | tail -1)"
[[ "$r" == *"android-app://$PKG"* ]] && r2=1 || r2=0
if [[ "$m" == *app=1* ]]; then ok '앱이 연 주소에 app=1 이 있음'
elif [ $r2 = 1 ]; then see "app=1 을 못 봄 · 처음 연 쪽으로는 앎 ($m)"
else bad "웹이 앱에서 열린 줄 모름 (app=1 없음 · 처음 연 쪽 $r) ($m)"; fi
if [ $r2 = 1 ]; then ok "처음 연 쪽도 우리 앱 ($r)"; else see "처음 연 쪽은 비어 있음(덤으로 보는 표시) ($r)"; fi

# 떠 있을 때 둘째 링크 = 우리 일감을 비우고 그 주소로 새로 엶
link "$DEMO&t=2"
if page 'demo=1&t=2(#.*)?$' 40; then
  n=$(urls | grep -c '/hisbooks/')
  c=$(ours | grep -c '^com.android.chrome/')
  t=$(tasks)
  if [ "$n" = 1 ] && [ "$c" = 1 ] && [ "$t" = 1 ]; then ok '떠 있을 때 온 링크: 그 주소로 열리고 창과 일감은 하나'; else bad "떠 있을 때 온 링크: 창이 늘어남 (쪽 $n · 화면 $c · 일감 $t)"; fi
else
  bad "떠 있을 때 온 링크: 그 주소가 안 열림 ($(urls | tr '\n' ' '))"
  sh_ 'logcat -d -b main,system,events -v brief' | grep -E 'ActivityTaskManager|wm_|am_|HisClass|Twa|cr_' | tail -400 > "$OUT/log-second.txt"
fi
shot 2-second
in_our_task '둘째 링크'
no_bar '둘째 링크' 2-second

# 떠 있을 때 아이콘(앞 시험과 상관없이, 지금 열린 쪽이 그대로인지만 봄)
was=$(urls | grep '/hisbooks/')
sh_ input keyevent KEYCODE_HOME
sleep 1
icon
sleep 5
f=$(front)
if [ -z "$was" ] || [ "$(urls | grep '/hisbooks/')" != "$was" ]; then
  bad "떠 있을 때 아이콘: 보던 쪽이 바뀜 ($was)"
elif [[ "$f" != *com.android.chrome/* ]]; then
  bad "떠 있을 때 아이콘: 앱이 앞으로 안 나옴 ($f)"
else
  ok '떠 있을 때 아이콘: 보던 쪽 그대로 앞으로 나옴'
fi

# ---------------------------------------------------------------- 알림(둘째 링크가 안 됐어도 지금 열린 체험 쪽에서 봄)
look eval 'demo=1' "Notification.requestPermission();1" press > /dev/null 2>&1
sleep 5
shot 3-ask
at=$(screen | look find 'permission_allow_button$')
if [ -n "$at" ]; then
  ok '알림 허락 창이 뜸'
  chrome_pid=$(pid com.android.chrome)
  our_pid=$(pid "$PKG")
  opened=$(opens)
  since=$(sh_ "date '+%m-%d %H:%M:%S.000'" | tr -d '\r')
  sh_ input tap $at
  tapped=$SECONDS
  for i in 1 4 10; do
    while [ $((SECONDS - tapped)) -lt $i ]; do sleep 0.2; done
    after "3-after-$i"
  done
  # 10초 때 모습으로 가림(크롬 안쪽을 볼 수 있는지와는 따로)
  now=$(where)
  [ "$(pid com.android.chrome)" = "$chrome_pid" ] || now="$now · 크롬이 죽었거나 다시 켜짐"
  [ "$(opens)" = "$opened" ] || now="$now · 우리 앱이 다시 켜짐"
  if grep '^3-after-10 ' "$OUT/shots.txt" | grep -qE 'white=(0\.[89]|1\.)'; then now="$now · 화면이 하얌"; fi
  if [ "$now" = '앞 화면 = 우리 일감 안의 크롬' ]; then ok '알림을 허락한 뒤: 앱이 그대로 앞에 있음'; else bad "알림을 허락한 뒤: $now (3-after-10.png · after.txt)"; fi
  while [ $((SECONDS - tapped)) -lt 20 ]; do sleep 0.5; done
  sh_ "logcat -d -b main,system,events,crash -v threadtime -t '$since'" | grep -E 'cr_|chromium|ActivityTaskManager|ActivityManager|wm_|am_|HisClass|Twa|TWA|FATAL|AndroidRuntime|DEBUG' | tail -4000 > "$OUT/log-allow.txt"
elif [ "$(sh_ getprop ro.build.version.sdk | tr -d '\r')" -ge 33 ]; then
  bad '알림 허락 창이 안 뜸 (3-ask.png)'
fi
p=$(notify 'demo=1')
if [[ "$p" == *'열려 있지 않음'* || "$p" == *'답하지 않음'* ]]; then
  bad "알림을 허락한 뒤: 체험 쪽을 30초 안에 못 봄 ($(where) · 크롬에 열린 것: $(raw_list | tr '\n' ' '))"
  # 앱을 한 번 앞으로 부른 뒤(다시 켜졌으면 보통 쪽일 수 있음) 알림 이름과 갈래를 마저 봄
  icon
  sleep 6
  if [ -n "$at" ]; then after 3-again; else shot 3-again; fi
  p=$(notify '/hisbooks/class.html')
  see "아이콘으로 다시 부른 뒤: $(where) · 알림 띄우기 답 $p (3-again.png)"
fi
sleep 4
sh_ dumpsys notification --noredact > "$OUT/notify.tmp"
if grep -E 'NotificationRecord\(' "$OUT/notify.tmp" | grep -q "pkg=$PKG"; then
  ok '알림이 히즈클래스 이름으로 뜸'
else
  bad "알림이 히즈클래스 이름으로 안 뜸 ($p)"
fi
if grep -q '히즈클래스 알림' "$OUT/notify.tmp"; then ok '알림 갈래 이름 = 히즈클래스 알림'; else bad '알림 갈래 이름이 다름'; fi
grep -E "$PKG|히즈클래스" "$OUT/notify.tmp" | head -60 > "$OUT/notify.txt"
rm -f "$OUT/notify.tmp"
sh_ cmd statusbar expand-notifications
sleep 2
shot 3-notify
sh_ cmd statusbar collapse
crash debug

# ---------------------------------------------------------------- 밖에서 엉뚱한 주소를 떠안김
stop
link 'https://example.com/hisbooks/class.html'
if ! page '/hisbooks/class\.html(#.*)?$' 40; then
  bad "엉뚱한 주소를 떠안긴 뒤: 보통 쪽이 안 열림 ($(urls | tr '\n' ' '))"
elif urls | grep -q example.com; then
  bad '엉뚱한 주소가 열림'
else
  ok '엉뚱한 주소는 버리고 보통처럼 엶'
fi

# ---------------------------------------------------------------- 폰이 어두운 모드여도 밝게(웹이 늘 밝게 열림) · 들어간 뒤의 첫 화면
stop
sh_ cmd uimode night yes
sleep 2
link "$DEMO"
for i in 1 2 3; do shot "4-dark-first-$i"; done
if page 'demo=1(#.*)?$' 60; then ok '어두운 폰: 체험 쪽이 열림'; else bad '어두운 폰: 체험 쪽이 안 열림'; fi
shot 4-dark
no_bar '어두운 폰' 4-dark
# 첫 장은 폰의 어두운 바탕 위로 앱이 열리는 중일 때가 많아 재지 않음. 나머지 두 장은 크롬이 겹쳐 어둑할 수 있어 0.3 까지(어두운 덮개였다면 0.1 아래)
some_light() { awk -v v="$(val "$1" light)" 'BEGIN { exit !(v > 0.3) }'; }
if some_light 4-dark-first-2 && some_light 4-dark-first-3 && bright 4-dark; then ok '어두운 폰: 켜지는 화면과 로그인 화면이 밝음'; else bad '어두운 폰: 어두운 화면이 있음 (4-dark*.png)'; fi

# 연습 자료의 학생으로 들어가 첫 화면까지. 연습 서버에 바로 로그인하고(화면을 안 누름), 그 주소를 앱으로 다시 부름 = 알림을 누른 것과 같은 길
HOMEPAGE="${DEMO}&hk=1&jn=1&lis=1&omr=1&vo=1"
# 열리는 동안의 모습과 폰이 무엇으로 바쁜지. 첫 값 = 그림 이름 · 둘째 값 = 몇 번
watch_home() {
  local i t0=$SECONDS
  for i in $(seq 1 "$2"); do
    shot "$1-$i"
    {
      echo "[$1-$i · $((SECONDS - t0))초]"
      where
      raw_list | cut -c1-220 | head -4
      sh_ 'top -b -q -n 1 -m 7 -o %CPU,RES,ARGS' | tr -d '\r' | cut -c1-120
    } >> "$OUT/home-why.txt" 2>&1
  done
}
look eval 'demo=1' "(()=>{const r=LecMock.rpc('lec_login',{p_name:'이바다',p_pin:'2345',p_dev:'시험'});LecMock.rpc('lec_consent',{p_key:r.key,p_choice:'agree',p_ver:Lec.CONSENT_VER});localStorage.setItem(Lec.LS.key,JSON.stringify(r.key));return 1})()" > "$OUT/home.txt" 2>&1
since=$(sh_ "date '+%m-%d %H:%M:%S.000'" | tr -d '\r')
link "$HOMEPAGE"
watch_home home 5
if ! page 'omr=1' 40; then
  bad '첫 화면: 연습 자료로 들어가지 못함 (home-why.txt)'
  sh_ "logcat -d -v time -T '$since'" | tr -d '\r' | tail -500 > "$OUT/log-home.txt"
  {
    sh_ 'cat /proc/meminfo' | head -5
    sh_ dumpsys activity processes | grep -iE 'anr|not responding' | head -8
    sh_ dumpsys meminfo com.android.chrome | head -40
  } >> "$OUT/home-why.txt" 2>&1
  # 껐다가 아는 채로 처음부터 켜 봄
  stop
  link "$HOMEPAGE"
  watch_home home-again 5
fi
if page 'omr=1' 40; then
  sleep 4
  look eval 'omr=1' "document.documentElement.className+' | '+document.querySelector('meta[name=theme-color]').content+' | '+!!document.querySelector('[data-act=me]')+' | '+innerWidth+'x'+innerHeight" >> "$OUT/home.txt" 2>&1
  shot 4-dark-home
  sh_ cmd uimode night no
  # 연 채로 폰의 밝기를 바꾸면 크롬이 화면을 새로 그림(안드로이드 16 은 3초 뒤에도 흰 화면일 때가 있음) → 다시 그려지는지 봄
  at=$SECONDS
  for i in 1 2 3 4 5 6 7 8; do
    sleep 3
    shot 10-home-switch
    drawn 10-home-switch && break
  done
  echo "연 채로 밝게 바꾸고 $((SECONDS - at))초 뒤 다시 그려짐 · 시계 줄 $(val 10-home-switch top)" >> "$OUT/home-night.txt"
  if drawn 10-home-switch; then ok '첫 화면: 연 채로 폰의 밝기를 바꿔도 다시 그려짐'; else bad '첫 화면: 연 채로 폰의 밝기를 바꾸면 빈 화면 (10-home-switch.png)'; fi
  # 밝은 폰에서 새로 엶. 안드로이드 16 의 크롬 133 은 위처럼 연 채로 바꾸면 시계 줄만 앱의 처음 색(크림)으로 둠 → 새로 열면 다시 초록이어야 함
  stop
  link "$HOMEPAGE"
  page 'omr=1' 40 || see '첫 화면: 밝은 폰에서 새로 열리지 않음'
  for i in 1 2 3 4 5 6 7 8; do
    sleep 3
    shot 10-home
    green 10-home && drawn 10-home && break
  done
  no_bar '첫 화면' 10-home
  if tail -1 "$OUT/home.txt" | grep -q 'nfh.*#1A6646 | true'; then ok "첫 화면: 새 모양으로 열림 ($(tail -1 "$OUT/home.txt"))"; else bad "첫 화면: 새 모양이 아님 ($(tail -1 "$OUT/home.txt"))"; fi
  if bright 4-dark-home && bright 10-home; then ok '첫 화면: 어두운 폰에서도 밝음'; else bad '첫 화면: 어두움 (4-dark-home.png · 10-home.png)'; fi
  if green 4-dark-home && green 10-home; then ok '첫 화면: 시계 줄이 머리와 같은 초록'; else bad "첫 화면: 시계 줄 색이 다름 (어두운 폰 $(val 4-dark-home top) · 밝은 폰 $(val 10-home top))"; fi
else
  bad '첫 화면: 다시 켜도 들어가지 못함 (home-why.txt)'
fi
sh_ cmd uimode night no

# ---------------------------------------------------------------- 홈 화면 아이콘
sh_ input keyevent KEYCODE_HOME
sleep 2
sh_ input swipe 540 1900 540 300 250
sleep 3
shot 5-icon
sh_ input swipe 540 1900 540 300 250
sleep 2
shot 5-icon-2
sh_ input keyevent KEYCODE_HOME

# ---------------------------------------------------------------- 켜지는 모습 영상(덮개와 쪽 사이에 흰 화면이 얼마나 보이는지 재려고)
film() {
  sh_ input keyevent KEYCODE_HOME
  sleep 3
  timeout 45 adb shell 'screenrecord --time-limit 15 --size 432x960 --bit-rate 1500000 /sdcard/film.mp4' < /dev/null > /dev/null 2>&1 &
  local rec=$!
  sleep 2
  icon
  wait $rec
  sleep 1
  adb pull /sdcard/film.mp4 "$OUT/film-$1.mp4" > /dev/null 2>&1 || see "켜지는 모습 $1: 영상을 못 찍음"
  sh_ rm -f /sdcard/film.mp4
}
for m in light dark; do
  [ $m = dark ] && sh_ cmd uimode night yes
  stop
  film "$m-cold"
  # 시작 화면은 크롬이 덮은 뒤에 닫힘(바로 닫으면 폰의 바탕화면이 비침). 남아 있으면 «뒤로»를 두 번 눌러야 함
  if sh_ dumpsys activity activities | tr -d '\r' | grep -E 'Hist +#[0-9]+: ActivityRecord' | grep -q "$PKG/.StartActivity"; then bad "켜지는 모습 $m: 쪽이 열렸는데 시작 화면이 아래에 남음"; else ok "켜지는 모습 $m: 쪽이 열리자 시작 화면은 닫힘"; fi
  # 크롬은 살아 있고 앱만 «뒤로»로 닫은 뒤(날마다 여는 모습)
  sh_ input keyevent KEYCODE_BACK
  sleep 2
  top=$(sh_ dumpsys activity activities | tr -d '\r' | grep -m1 -E 'topResumedActivity=|ResumedActivity:')
  case "$top" in
    *"$PKG"*) bad "켜지는 모습 $m: «뒤로»를 눌렀는데 시작 화면이 남음" ;;
    *com.android.chrome*|'') see "켜지는 모습 $m: «뒤로» 뒤의 맨 위 화면 = ${top:-못 읽음}" ;;
    *) ok "켜지는 모습 $m: «뒤로» 한 번에 앱이 닫힘" ;;
  esac
  film "$m-warm"
done
sh_ cmd uimode night no

# ---------------------------------------------------------------- 스토어에 올릴 것처럼 줄인 앱
stop
crash wrong-link
if [ -f "$APKS/app-release-test.apk" ]; then
  adb uninstall "$PKG"
  adb logcat -c
  if adb install -r "$APKS/app-release-test.apk"; then
    link "$DEMO"
    if page 'demo=1(#.*)?$' 60; then ok '줄인 앱: 체험 쪽이 열림'; else bad '줄인 앱: 체험 쪽이 안 열림'; fi
    shot 6-release
    in_our_task '줄인 앱'
    stop
    icon
    sleep 9
    o=$(last_open)
    if [ "$(opens)" -ge 2 ]; then ok "줄인 앱: 처음 켬 $o ms"; else bad '줄인 앱: 아이콘으로 안 열림'; fi
    in_our_task '줄인 앱 아이콘'
    crash release
  else
    bad '줄인 앱: 설치 안 됨'
  fi
else
  bad '줄인 앱 파일이 없음'
fi

# ---------------------------------------------------------------- 크롬을 한 번도 안 연 폰(삼성 인터넷만 쓰던 폰)에서 초대 링크로 처음 켬
# 바라는 차례 = 우리 안내 → 크롬 첫 화면 → («뒤로») → 우리 안내 → 크롬 첫 화면 → («계정 없이 사용») → 초대 쪽
CMD_NEW="chrome --disable-digital-asset-link-verification-for-url=https://goodmannerboy.github.io --host-resolver-rules=\"MAP *.supabase.co ~NOTFOUND\""
new_chrome() {
  local i xml at road='' backed=''
  local log="$OUT/new-chrome.txt"
  # 비우자마자 시스템이 크롬을 다시 깨우므로, «첫 화면 끄기»를 뺀 설정을 비우기 전에 넣음
  printf '%s\n' "$CMD_NEW" > "$OUT/chrome-command-line-new.txt"
  adb push "$OUT/chrome-command-line-new.txt" /data/local/tmp/chrome-command-line
  sh_ chmod 644 /data/local/tmp/chrome-command-line
  sh_ "am force-stop $PKG"
  {
    echo "크롬 비우기: $(sh_ pm clear com.android.chrome) · 앱 비우기: $(sh_ pm clear "$PKG")"
    for i in ro.test_harness persist.sys.test_harness ro.debuggable; do echo "$i = $(sh_ getprop $i)"; done
    echo "device_demo_mode = $(sh_ settings get global device_demo_mode)"
  } > "$log" 2>&1
  sh_ cmd locale set-app-locales com.android.chrome --user 0 --locales ko-KR
  adb logcat -c
  link "${H}class-app.html?c=0123456789abcdef0123456789abcdef&w=s"
  for i in 1 2 3 4 5 6 7 8 9; do
    sleep 4
    shot "7-new-chrome-$i"
    xml=$(screen)
    { echo "[$i]"; front; echo "$xml" | look words; echo "열린 쪽: $(urls 2> /dev/null | tr '\n' ' ')"; } >> "$log" 2>&1
    if echo "$xml" | grep -q '크롬(Chrome) 화면이'; then
      road="$road 안내"
      at=$(echo "$xml" | look word '^계속하기$')
      echo "누름 계속하기 $at" >> "$log"
      [ -n "$at" ] && sh_ input tap $at
    elif front | grep -q 'firstrun'; then
      road="$road 크롬"
      if [ -z "$backed" ]; then
        backed=1
        echo '누름 뒤로' >> "$log"
        sh_ input keyevent KEYCODE_BACK
      else
        at=$(echo "$xml" | look find '(signin_fre_dismiss_button|terms_accept|dismiss_button|negative_button|button_secondary)$')
        [ -z "$at" ] && at=$(echo "$xml" | look word '^(계정 없이 사용|로그아웃 상태 유지|나중에|사용 안함|동의하고 계속)$')
        echo "누름 크롬 아래 단추 $at" >> "$log"
        [ -n "$at" ] && sh_ input tap $at
      fi
    elif urls | grep -qE '/class(-app)?\.html'; then
      road="$road 쪽"
      break
    else
      road="$road ?"
    fi
  done
  echo "지나온 길:$road" | tee -a "$log"
  case "$road" in
    ' 안내 크롬 안내 크롬'*' 쪽'|' ? 안내 크롬 안내 크롬'*' 쪽') ok "처음 쓰는 크롬: 안내 → 크롬 첫 화면 → 뒤로 → 안내 → 크롬 첫 화면 → 초대 쪽 ($road )" ;;
    ' 쪽'|' ? 쪽') see "처음 쓰는 크롬: 이 가상 폰의 크롬은 첫 화면 없이 열림 · 안내도 안 나옴 ($road )" ;;
    *' 쪽') bad "처음 쓰는 크롬: 초대 쪽까지는 갔지만 차례가 다름 ($road )" ;;
    *) bad "처음 쓰는 크롬: 초대 쪽까지 못 감 ($road )" ;;
  esac
  sleep 6
  shot 7-new-chrome-end
  # 서버를 막아 둔 가상 폰이라, 코드가 제대로 따라갔으면 «인터넷 연결을 확인해 주세요»에서 멈춤(코드가 없으면 이름 칸이 뜸)
  xml=$(screen)
  { echo '[끝]'; echo "$xml" | look words; } >> "$log" 2>&1
  if echo "$xml" | grep -q '인터넷 연결을 확인해 주세요'; then ok '처음 쓰는 크롬: 초대 코드가 끝까지 따라감'; else bad '처음 쓰는 크롬: 초대 코드가 안 따라감 (7-new-chrome-end.png)'; fi
  in_our_task '처음 쓰는 크롬'
  if sh_ dumpsys activity activities | tr -d '\r' | grep -E 'Hist +#[0-9]+: ActivityRecord' | grep -q "$PKG/.StartActivity"; then bad '처음 쓰는 크롬: 쪽이 열렸는데 시작 화면이 아래에 남음'; else ok '처음 쓰는 크롬: 쪽이 열리자 시작 화면이 닫힘'; fi
  no_bar '처음 쓰는 크롬' 7-new-chrome-end
  # 다음부터는 안내 없이 바로 열림
  stop
  icon
  if page '/class\.html(#.*)?$' 40 && ! screen | grep -q '크롬(Chrome) 화면이'; then ok '처음 쓰는 크롬: 다음에 켤 때는 안내 없이 바로 열림'; else bad '처음 쓰는 크롬: 다음에 켤 때 바로 안 열림'; fi
  shot 7-new-chrome-next
  crash new-chrome
}
new_chrome

# 같은 폰을 링크 없이 아이콘으로 처음 켬: 안내 → 크롬 첫 화면 → «뒤로» → 다시 안내
new_chrome_icon() {
  local i xml at road='' seen=''
  local log="$OUT/new-chrome-icon.txt"
  sh_ "am force-stop $PKG"
  sh_ pm clear com.android.chrome
  sh_ pm clear "$PKG"
  sh_ cmd locale set-app-locales com.android.chrome --user 0 --locales ko-KR
  adb logcat -c
  icon
  for i in 1 2 3 4 5 6 7 8; do
    sleep 3
    xml=$(screen)
    { echo "[$i]"; front; echo "$xml" | look words; } >> "$log" 2>&1
    if echo "$xml" | grep -q '크롬(Chrome) 화면이'; then
      road="$road 안내"
      shot "9-new-icon-$i"
      [ -n "$seen" ] && break
      at=$(echo "$xml" | look word '^계속하기$')
      [ -n "$at" ] && sh_ input tap $at
    elif front | grep -q 'firstrun'; then
      road="$road 크롬"
      seen=1
      sh_ input keyevent KEYCODE_BACK
    else
      road="$road ?"
    fi
  done
  echo "지나온 길:$road" | tee -a "$log"
  if echo "$road" | grep -qE '안내 (\? )*크롬 (\? )*안내$'; then ok "처음 쓰는 크롬 · 아이콘: 안내 → 크롬 첫 화면 → 뒤로 → 안내 ($road )"; else bad "처음 쓰는 크롬 · 아이콘: 뒤로 뒤에 안내가 안 나옴 ($road )"; fi
  # 어두운 폰에서의 안내(밝은 그대로여야 함) · 글자를 가장 크게 한 모습(크롬은 아직 «처음»이라 다시 켜면 또 안내)
  sh_ cmd uimode night yes
  sh_ "am force-stop $PKG"; icon; sleep 7
  if screen | grep -q '크롬(Chrome) 화면이'; then
    shot 9-new-icon-dark
    if bright 9-new-icon-dark; then ok '처음 쓰는 크롬 · 아이콘: 어두운 폰에서도 안내가 밝음'; else bad '처음 쓰는 크롬 · 아이콘: 안내가 어두움 (9-new-icon-dark.png)'; fi
  else see '처음 쓰는 크롬 · 아이콘: 어두운 폰의 안내를 못 찍음'; fi
  sh_ cmd uimode night no
  sh_ settings put system font_scale 2.0
  sh_ "am force-stop $PKG"; icon; sleep 7
  if screen | grep -q '크롬(Chrome) 화면이'; then shot 9-new-icon-big; else see '처음 쓰는 크롬 · 아이콘: 큰 글자 모습을 못 찍음'; fi
  sh_ settings put system font_scale 1.0
  crash new-chrome-icon
}
grep -q '첫 화면 없이 열림' "$OUT/result.txt" || new_chrome_icon

# 첫 화면이 안 나온 폰이면, 크롬을 비우고 아이콘으로 켜도 안 나오는지만 적어 둠(우리 앱 탓인지 폰 탓인지 가림)
if grep -q '첫 화면 없이 열림' "$OUT/result.txt"; then
  sh_ pm clear com.android.chrome
  sh_ 'am start -n com.android.chrome/com.google.android.apps.chrome.Main -a android.intent.action.MAIN -c android.intent.category.LAUNCHER'
  sleep 8
  shot 8-chrome-alone
  see "크롬을 비우고 크롬 아이콘으로 켰을 때: $(front)"
fi

echo '끝까지 돌았음' >> "$OUT/result.txt"
