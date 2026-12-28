#!/bin/bash
# 조립 기계(macOS)에서 한 단계씩: release · web · build · unit · iphone · ipad · leave
set -uo pipefail
cd "$(dirname "$0")/.." || exit 1
. ci/xg.sh
OUT="${OUT:-$PWD/../out}"
# 화면 시험이 열 웹 = main 을 받은 것(site) 위에 우리가 고친 것(web)을 덧입힌 것
WEB="$PWD/../site"
# 결과를 남길 칸(ios/<이름>/)
NAME="${NAME:-arm}"
DD="$PWD/../dd"
PORT=8977
mkdir -p "$OUT"

say() { echo "$*" | tee -a "$OUT/result.txt"; }

# 기록은 통째로 남기고 화면에는 끝부분만
xc() {
  local log="$1"; shift
  xcodebuild "$@" > "$OUT/$log" 2>&1
  local rc=$?
  tail -40 "$OUT/$log"
  return $rc
}

errors() { grep -E 'error:' "$OUT/$1" | sort -u | head -40 | tee -a "$OUT/result.txt"; }

release() {
  { sw_vers; uname -m; sysctl -n hw.ncpu hw.memsize; } | tee "$OUT/machine.txt"
  plutil -lint Config/Info.plist Config/HisClass.entitlements Res/PrivacyInfo.xcprivacy || { say "실패 설정 파일 꼴"; exit 1; }
  xg generate > "$OUT/project.txt" 2>&1 || { say "실패 프로젝트 만들기"; tail -20 "$OUT/project.txt" | tee -a "$OUT/result.txt"; exit 1; }
  xcodebuild -version | tee "$OUT/xcode.txt"
  xc build-release.txt -project HisClass.xcodeproj -scheme HisClass -configuration Release -sdk iphoneos \
    -destination 'generic/platform=iOS' -derivedDataPath "$DD" CODE_SIGNING_ALLOWED=NO build \
    || { say "실패 배포 판 조립"; errors build-release.txt; exit 1; }
  local app="$DD/Build/Products/Release-iphoneos/HisClass.app"
  # 시험 판의 길(실행 인자)이 배포 판에 없음. 짧은 글은 기계어에 녹아 안 보이므로 그 부분에 있는 긴 글로도 봄
  strings -a "$app/HisClass" > "$DD/strings.txt"
  if grep -qE 'hcBase|hcToken|hcReset|__hcStyle|localhost|XCTestConfigurationFilePath' "$DD/strings.txt"; then say "실패 배포 판에 시험 판의 길이 남음"; exit 1; fi
  plutil -p "$app/Info.plist" > "$OUT/info-release.txt"
  if grep -qE 'hcBase|hcToken|NSAppTransportSecurity' "$OUT/info-release.txt"; then say "실패 배포 판 Info.plist 에 시험 값"; exit 1; fi
  [ "$NAME" = arm ] && (cd "$DD/Build/Products/Release-iphoneos" && zip -qry "$OUT/HisClass-unsigned.app.zip" HisClass.app)
  say "통과 배포 판 조립(서명 없음)"
}

web() {
  if ! python3 ../web/patch.py "$WEB" "$WEB" > "$OUT/web.txt" 2>&1; then
    say "실패 웹 덧입히기(main 이 바뀌어 자리가 안 맞음)"
    tail -5 "$OUT/web.txt" | tee -a "$OUT/result.txt"
    exit 1
  fi
  cat "$OUT/web.txt"
  grep -q 'HisClass' "$WEB/class.html" || { say "실패 웹 덧입히기(class.html 에 HisClass 가 없음)"; exit 1; }
  if [ -f ../web/class-privacy.html ]; then
    cp ../web/class-privacy.html "$WEB/"
  elif [ ! -f "$WEB/class-privacy.html" ]; then
    # 아직 없으면 빈 쪽(화면 시험에서 누르지 않음)
    echo '<!doctype html><html lang="ko"><meta charset="utf-8"><title>히즈클래스</title></html>' > "$WEB/class-privacy.html"
  fi
  say "통과 웹 덧입히기"
}

build() {
  # 이 기계 안에서만: 시험 서버(http)로 열고, 알림 · 주소로 켜져도 바깥으로 나가지 않게 함
  plutil -replace NSAppTransportSecurity -json '{"NSAllowsLocalNetworking":true}' Config/Info.plist
  plutil -replace hcBase -string "http://localhost:$PORT/hisbooks/" Config/Info.plist
  plutil -replace hcToken -string "$(printf 'ab%.0s' $(seq 1 32))" Config/Info.plist
  xc build-debug.txt -project HisClass.xcodeproj -scheme HisClass -configuration Debug -sdk iphonesimulator \
    -destination 'generic/platform=iOS Simulator' -derivedDataPath "$DD" CODE_SIGNING_ALLOWED=NO \
    ONLY_ACTIVE_ARCH=NO ARCHS="$(uname -m)" build-for-testing \
    || { say "실패 시험 판 조립"; errors build-debug.txt; exit 1; }
  say "통과 시험 판 조립"
}

# 가장 새 iOS 의 그 이름 시뮬레이터(앞 이름부터)
find_sim() { xcrun simctl list devices available -j | python3 ci/find_sim.py "$@"; }

serve() {
  local at="http://127.0.0.1:$PORT/hisbooks/class.html"
  # 앞 시험이 «고장 난 척»을 되돌리지 못하고 멈췄을 수 있음
  curl -fs -o /dev/null --data ok "http://127.0.0.1:$PORT/__host/web" 2>/dev/null
  curl -fsL -o /dev/null "$at" 2>/dev/null && return 0
  nohup python3 ci/serve.py "$WEB" "$OUT" "$PORT" > "$OUT/serve-start.txt" 2>&1 &
  for _ in $(seq 1 30); do
    curl -fsL -o /dev/null "$at" 2>/dev/null && return 0
    sleep 1
  done
  say "실패 시험 서버"; cat "$OUT/serve-start.txt"; exit 1
}

# 그 자리의 짐(맥이 도중에 멈추면 마지막으로 남은 줄이 단서)
load() { echo "$(date +%T) $1 · $(uptime | sed 's/.*load/load/') · $(perl -e 'alarm 6; exec @ARGV' memory_pressure 2>/dev/null | tail -1)" | tee -a "$OUT/beat.txt"; }

# 켠 직후에는 짐이 수백까지 오름(12-29 인텔 맥 488) → 가라앉은 뒤에 시험. 길어도 5분
calm() {
  local i
  for i in $(seq 1 30); do
    [ "$(sysctl -n vm.loadavg | awk '{print int($2)}')" -lt 12 ] && break
    sleep 10
  done
  load "가라앉음 $((i * 10 - 10))초"
}

# 한국어로 정해 두고 켬(이미 켜 두었으면 그대로). 켜기 앞뒤로 결과를 남김 = 켜다가 맥이 멈춰도 어디까지 왔는지 앎
wake() {
  local id="$1" pre="$HOME/Library/Developer/CoreSimulator/Devices/$1/data/Library/Preferences"
  [ "$(cat "$OUT/.udid" 2>/dev/null)" = "$id" ] && xcrun simctl bootstatus "$id" -b > /dev/null && return 0
  load "가상 기기 켜는 중 $id"; leave
  # 켜기 전에 적어 두면 한 번만 켜도 한국어로 뜸
  mkdir -p "$pre"
  [ -f "$pre/.GlobalPreferences.plist" ] || echo '<?xml version="1.0" encoding="UTF-8"?><plist version="1.0"><dict/></plist>' > "$pre/.GlobalPreferences.plist"
  plutil -replace AppleLanguages -json '["ko-KR"]' "$pre/.GlobalPreferences.plist"
  plutil -replace AppleLocale -string ko_KR "$pre/.GlobalPreferences.plist"
  xcrun simctl boot "$id" 2>&1 | tee -a "$OUT/beat.txt"
  xcrun simctl bootstatus "$id" -b > /dev/null
  load "켜짐"
  if ! xcrun simctl spawn "$id" defaults read -g AppleLanguages 2>/dev/null | grep -q ko; then
    load "한국어가 아니라 다시 켬"
    xcrun simctl spawn "$id" defaults write -g AppleLanguages -array ko-KR
    xcrun simctl spawn "$id" defaults write -g AppleLocale -string ko_KR
    xcrun simctl shutdown "$id"
    xcrun simctl boot "$id"
    xcrun simctl bootstatus "$id" -b > /dev/null
  fi
  xcrun simctl status_bar "$id" override --time 9:41 --batteryState charged --batteryLevel 100
  echo "$id" > "$OUT/.udid"
  load "준비됨"; calm; leave
}

# 이름 · 시뮬레이터 번호 · 시험할 것들
tests() {
  local name="$1" id="$2" plan rc; shift 2
  wake "$id"
  xcrun simctl list devices | grep "$id" >> "$OUT/sim.txt"
  plan=$(ls "$DD"/Build/Products/*.xctestrun | head -1)
  xc "test-$name.txt" test-without-building -xctestrun "$plan" -destination "id=$id" -resultBundlePath "$DD/$name-$$.xcresult" \
    -parallel-testing-enabled NO "$@"
  rc=$?
  # 앱이 스스로 남긴 기록 줄은 뺌
  grep -E "^Test Case .*(passed|failed)|error:" "$OUT/test-$name.txt" | grep -vE 'HisClass\[|ProcessSuspension' | sort -u >> "$OUT/result.txt"
  grep -E "Executed [0-9]+ test" "$OUT/test-$name.txt" | tail -1 >> "$OUT/result.txt"
  if [ $rc -eq 0 ]; then say "통과 $name"; else say "실패 $name ($rc)"; fi
  load "$name 끝"
  if [ "$name" = iphone ]; then say "$(cat "$OUT/result-paste.txt" 2>/dev/null || echo '못 봄 · 붙여넣기')"; fi
  if [ "$name" = iphone ]; then say "$(cat "$OUT/result-dark.txt" 2>/dev/null || echo '못 봄 · 어두움')"; fi
  if [ "$name" = iphone ]; then say "확인 · 앱 안 웹의 webkitSpeechRecognition: $(cat "$OUT/speech-web.txt" 2>/dev/null || echo '못 봄')"; fi
  # 앱이 켜지는 차례를 스스로 적은 것(시험 판에만 있음)
  cp "$(xcrun simctl get_app_container "$id" io.github.goodmannerboy.hisclass data 2>/dev/null)/tmp/steps.txt" "$OUT/steps-$name.txt" 2>/dev/null
  xcrun simctl spawn "$id" log show --last 12m --style compact --predicate 'process == "HisClass" AND messageType >= 16' 2>/dev/null | tail -300 > "$OUT/log-$name.txt"
  return $rc
}

# PHONES · PADS = 쉼표로 나눈 이름(앞 이름부터) · IOS = 쓸 iOS 의 앞 번호(비면 가장 새것)
pick() {
  local names
  IFS=',' read -r -a names <<< "$1"
  find_sim "${names[@]}"
}
phone() { pick "${PHONES:-iPhone 17,iPhone 17 Pro,iPhone 17e,iPhone 16e}"; }

unit() {
  local id
  id=$(phone) || { say "실패 아이폰 시뮬레이터 없음"; exit 1; }
  tests unit "$id" -only-testing:HisClassTests
}

iphone() {
  local id
  id=$(phone) || { say "실패 아이폰 시뮬레이터 없음"; exit 1; }
  serve
  tests iphone "$id" -only-testing:HisClassUITests
}

ipad() {
  local id
  id=$(pick "${PADS:-iPad (A16),iPad Air 11-inch (M4),iPad Pro 11-inch (M5)}") || { say "실패 아이패드 시뮬레이터 없음"; exit 1; }
  # 앞의 아이폰은 끔(메모리)
  [ -f "$OUT/.udid" ] && xcrun simctl shutdown "$(cat "$OUT/.udid")"
  serve
  tests ipad "$id" -only-testing:HisClassUITests/FlowTests/test1First -only-testing:HisClassUITests/FlowTests/test5OpenLink \
    -only-testing:HisClassUITests/FlowTests/test7Ask
}

# store-app-out 가지의 ios/<이름>/ 칸에 그림 · 기록 · 앱 파일(부딪치면 다시 받아 얹기 · 7번까지). 맥이 도중에 멈춰도 앞 단계 결과가 남게 단계마다 부름
leave() {
  local url="https://x-access-token:${TOKEN}@github.com/${GITHUB_REPOSITORY}.git" dir i
  for i in 1 2 3 4 5 6 7; do
    dir=$(mktemp -d)
    if ! git clone -q --depth 1 --branch store-app-out "$url" "$dir" 2>/dev/null; then
      git init -q "$dir"
      git -C "$dir" checkout -q --orphan store-app-out
      git -C "$dir" remote add origin "$url"
    fi
    git -C "$dir" rm -rq --ignore-unmatch "ios/$NAME"
    mkdir -p "$dir/ios/$NAME"
    cp "$OUT"/*.png "$OUT"/*.txt "$OUT"/*.zip "$dir/ios/$NAME/" 2>/dev/null
    echo "${GITHUB_SHA}" > "$dir/ios/$NAME/commit.txt"
    git -C "$dir" add -A ios
    git -C "$dir" -c user.name='github-actions[bot]' -c user.email='41898282+github-actions[bot]@users.noreply.github.com' \
      commit -q -m "ios $NAME ${GITHUB_SHA:0:7}" || return 0
    git -C "$dir" push -q origin HEAD:store-app-out && return 0
    sleep $((i * 4 + RANDOM % 6))
  done
  echo "가지에 못 남김"
  return 1
}

"$1"
