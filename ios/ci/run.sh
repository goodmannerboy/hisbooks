#!/bin/bash
# 조립 기계(macOS)에서 한 단계씩: release · build · iphone · ipad · leave
set -uo pipefail
cd "$(dirname "$0")/.." || exit 1
OUT="${OUT:-$PWD/../out}"
WEB="$PWD/../web"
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
  plutil -lint Config/Info.plist Config/HisClass.entitlements Res/PrivacyInfo.xcprivacy || exit 1
  which xcodegen > /dev/null || HOMEBREW_NO_AUTO_UPDATE=1 brew install xcodegen
  xcodegen generate || { say "실패 프로젝트 만들기"; exit 1; }
  xcodebuild -version | tee "$OUT/xcode.txt"
  xc build-release.txt -project HisClass.xcodeproj -scheme HisClass -configuration Release -sdk iphoneos \
    -destination 'generic/platform=iOS' -derivedDataPath "$DD" CODE_SIGNING_ALLOWED=NO build \
    || { say "실패 배포 판 조립"; errors build-release.txt; exit 1; }
  local app="$DD/Build/Products/Release-iphoneos/HisClass.app"
  # 시험 판의 길(실행 인자)이 배포 판에 없음. 짧은 글은 기계어에 녹아 안 보이므로 그 부분에 있는 긴 글로도 봄
  strings -a "$app/HisClass" > "$DD/strings.txt"
  if grep -qE 'hcBase|hcToken|hcReset|localhost|XCTestConfigurationFilePath' "$DD/strings.txt"; then say "실패 배포 판에 시험 판의 길이 남음"; exit 1; fi
  plutil -p "$app/Info.plist" > "$OUT/info-release.txt"
  if grep -qE 'hcBase|hcToken|NSAppTransportSecurity' "$OUT/info-release.txt"; then say "실패 배포 판 Info.plist 에 시험 값"; exit 1; fi
  (cd "$DD/Build/Products/Release-iphoneos" && zip -qry "$OUT/HisClass-unsigned.app.zip" HisClass.app)
  say "통과 배포 판 조립(서명 없음)"
}

build() {
  # 이 기계 안에서만: 시험 서버(http)로 열고, 알림 · 주소로 켜져도 바깥으로 나가지 않게 함
  plutil -replace NSAppTransportSecurity -json '{"NSAllowsLocalNetworking":true}' Config/Info.plist
  plutil -replace hcBase -string "http://localhost:$PORT/hisbooks/" Config/Info.plist
  plutil -replace hcToken -string "$(printf 'ab%.0s' $(seq 1 32))" Config/Info.plist
  xc build-debug.txt -project HisClass.xcodeproj -scheme HisClass -configuration Debug -sdk iphonesimulator \
    -destination 'generic/platform=iOS Simulator' -derivedDataPath "$DD" CODE_SIGNING_ALLOWED=NO build-for-testing \
    || { say "실패 시험 판 조립"; errors build-debug.txt; exit 1; }
  say "통과 시험 판 조립"
}

# 가장 새 iOS 의 그 이름 시뮬레이터(앞 이름부터)
find_sim() { xcrun simctl list devices available -j | python3 ci/find_sim.py "$@"; }

serve() {
  local at="http://127.0.0.1:$PORT/hisbooks/class.html"
  curl -fsL -o /dev/null "$at" 2>/dev/null && return 0
  nohup python3 ci/serve.py "$WEB" "$OUT" "$PORT" > "$OUT/serve-start.txt" 2>&1 &
  for _ in $(seq 1 30); do
    curl -fsL -o /dev/null "$at" 2>/dev/null && return 0
    sleep 1
  done
  say "실패 시험 서버"; cat "$OUT/serve-start.txt"; exit 1
}

# 이름 · 시뮬레이터 번호 · 시험할 것들
tests() {
  local name="$1" id="$2" plan rc; shift 2
  serve
  echo "$id" > "$OUT/.udid"
  xcrun simctl boot "$id" 2>/dev/null
  xcrun simctl bootstatus "$id" -b > /dev/null
  xcrun simctl spawn "$id" defaults write -g AppleLanguages -array ko-KR
  xcrun simctl spawn "$id" defaults write -g AppleLocale -string ko_KR
  xcrun simctl shutdown "$id"
  xcrun simctl boot "$id"
  xcrun simctl bootstatus "$id" -b > /dev/null
  xcrun simctl status_bar "$id" override --time 9:41 --batteryState charged --batteryLevel 100
  plan=$(ls "$DD"/Build/Products/*.xctestrun | head -1)
  xc "test-$name.txt" test-without-building -xctestrun "$plan" -destination "id=$id" -resultBundlePath "$DD/$name-$$.xcresult" \
    -parallel-testing-enabled NO "$@"
  rc=$?
  grep -E "^Test Case .*(passed|failed)|error:|Executed [0-9]+ test" "$OUT/test-$name.txt" | sort -u >> "$OUT/result.txt"
  if [ $rc -eq 0 ]; then say "통과 $name"; else say "실패 $name ($rc)"; fi
  xcrun simctl spawn "$id" log show --last 12m --style compact --predicate 'process == "HisClass" AND messageType >= 16' 2>/dev/null | tail -300 > "$OUT/log-$name.txt"
  xcrun simctl shutdown "$id"
  return $rc
}

iphone() {
  local id
  id=$(find_sim "iPhone 17" "iPhone 17 Pro" "iPhone 17e" "iPhone 16e") || { say "실패 아이폰 시뮬레이터 없음"; exit 1; }
  tests iphone "$id" -only-testing:HisClassTests -only-testing:HisClassUITests
}

ipad() {
  local id
  id=$(find_sim "iPad (A16)" "iPad Air 11-inch (M4)" "iPad Pro 11-inch (M5)") || { say "실패 아이패드 시뮬레이터 없음"; exit 1; }
  tests ipad "$id" -only-testing:HisClassUITests/FlowTests/test1First -only-testing:HisClassUITests/FlowTests/test5OpenLink
}

# store-app-out 가지의 ios/ 칸에 그림 · 기록 · 앱 파일(부딪치면 다시 받아 얹기 · 5번까지)
leave() {
  local url="https://x-access-token:${TOKEN}@github.com/${GITHUB_REPOSITORY}.git" dir i
  for i in 1 2 3 4 5; do
    dir=$(mktemp -d)
    if ! git clone -q --depth 1 --branch store-app-out "$url" "$dir" 2>/dev/null; then
      git init -q "$dir"
      git -C "$dir" checkout -q --orphan store-app-out
      git -C "$dir" remote add origin "$url"
    fi
    git -C "$dir" rm -rq --ignore-unmatch ios
    mkdir -p "$dir/ios"
    cp "$OUT"/*.png "$OUT"/*.txt "$OUT"/*.zip "$dir/ios/" 2>/dev/null
    echo "${GITHUB_SHA}" > "$dir/ios/commit.txt"
    git -C "$dir" add -A ios
    git -C "$dir" -c user.name='github-actions[bot]' -c user.email='41898282+github-actions[bot]@users.noreply.github.com' \
      commit -q -m "ios ${GITHUB_SHA:0:7}" || return 0
    git -C "$dir" push -q origin HEAD:store-app-out && return 0
    sleep $((i * 5))
  done
  echo "가지에 못 남김"
  return 1
}

"$1"
