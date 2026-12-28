#!/bin/bash
# 앱스토어 판: 조립 → 권한 붙이기 → 배포 서명으로 내보내기 → 확인 → 올리기(ios-release.yml 이 부름)
# WHAT = 확인만 · 올리기 · 시험(열쇠 없이 2번까지만. store-app 에 올릴 때마다 돌아 이 길이 살아 있는지 봄)
# 누구나 볼 수 있는 기록에 계정 이름이 남지 않게 xcodebuild 의 말은 파일로만 받고 걸러서 보임
set -uo pipefail
cd "$(dirname "$0")/.." || exit 1
W=$(mktemp -d)
KEY="$W/key"
trap 'rm -f "$KEY"' EXIT
if [ "$WHAT" != 시험 ]; then
  printf '%s\n' "$ASC_KEY_P8" > "$KEY"
  chmod 600 "$KEY"
  unset ASC_KEY_P8
fi

say() { echo "$*" | tee -a "$GITHUB_STEP_SUMMARY"; [ -z "${OUT:-}" ] || echo "$*" >> "$OUT/result.txt"; }
stop() { if [ "$WHAT" = 시험 ]; then say "실패 올리기 순서 · $1"; else say "멈춤: $1"; fi; exit 1; }
show() { grep -E 'error:|\*\* .* \*\*' "$1" | sed -E 's/(Distribution|Development): [^"]*/\1/g; s/[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+/(메일)/g; s/(team|Team|account|Account) "[^"]*"/\1/g' | sort -u | head -20; }
xc() { local log="$W/$1.txt"; shift; xcodebuild "$@" > "$log" 2>&1; local rc=$?; show "$log" | tee ${OUT:+-a "$OUT/release.txt"}; return $rc; }

val() { /usr/libexec/PlistBuddy -c "Print :$1" "$2" 2> /dev/null; }
. ci/xg.sh

xg generate -q > "$W/project.txt" 2>&1 || { tail -5 "$W/project.txt"; stop "프로젝트 만들기"; }

# 1 서명 없이 묶음 만들기(등록된 기기 · 개발 인증서가 없어도 됨)
if [ -n "$VERSION" ]; then [[ "$VERSION" =~ ^[0-9]+\.[0-9]+(\.[0-9]+)?$ ]] || stop "판 번호 꼴"; fi
A="$W/HisClass.xcarchive"
xc archive -project HisClass.xcodeproj -scheme HisClass -configuration Release -destination 'generic/platform=iOS' \
  -archivePath "$A" -derivedDataPath "$W/dd" CODE_SIGNING_ALLOWED=NO CURRENT_PROJECT_VERSION="$BUILD" ${VERSION:+MARKETING_VERSION="$VERSION"} archive \
  || stop "조립"
APP="$A/Products/Applications/HisClass.app"
[ -d "$APP" ] || stop "묶음에 앱이 없음"

# 2 권한은 서명에 실려 감: 서명 없는 묶음을 그대로 내보내면 알림 권한이 빠짐 → 임시 서명으로 붙여 둠(스토어 값 production)
cp Config/HisClass.entitlements "$W/app.entitlements"
plutil -replace aps-environment -string production "$W/app.entitlements"
codesign --force --sign - --entitlements "$W/app.entitlements" --generate-entitlement-der "$APP" 2> /dev/null || stop "권한 붙이기"

if [ "$WHAT" = 시험 ]; then
  codesign -d --entitlements - --xml "$APP" > "$W/got.plist" 2> /dev/null
  [ "$(val aps-environment "$W/got.plist")" = production ] || stop "알림 권한이 안 붙음"
  [ "$(val com.apple.developer.associated-domains:0 "$W/got.plist")" = applinks:goodmannerboy.github.io ] || stop "링크 권한이 안 붙음"
  [ "$(val ApplicationProperties:CFBundleIdentifier "$A/Info.plist")" = io.github.goodmannerboy.hisclass ] || stop "묶음이 앱 꼴이 아님"
  [ "$(val CFBundleVersion "$APP/Info.plist")" = "$BUILD" ] || stop "묶음 번호"
  if val hcBase "$APP/Info.plist" > /dev/null; then stop "시험 값이 남음"; fi
  [ "$(lipo -archs "$APP/HisClass" | tr -d ' ')" = arm64 ] || stop "폰에서 도는 앱이 아님"
  say "통과 올리기 순서(조립 · 알림과 링크 권한까지. 애플 서명은 열쇠가 있어야 봄)"
  exit 0
fi

# 3 내보내기: 배포 인증서와 프로필은 애플이 맡음(API 열쇠로)
options() {
  local f="$W/$1.plist"
  plutil -create xml1 "$f"
  plutil -insert method -string app-store-connect "$f"
  plutil -insert destination -string "$1" "$f"
  plutil -insert signingStyle -string automatic "$f"
  plutil -insert teamID -string "$APPLE_TEAM_ID" "$f"
  plutil -insert manageAppVersionAndBuildNumber -bool false "$f"
  plutil -insert uploadSymbols -bool true "$f"
}
send() {
  options "$1"
  xc "$1" -exportArchive -archivePath "$A" -exportPath "$W/$1" -exportOptionsPlist "$W/$1.plist" -allowProvisioningUpdates \
    -authenticationKeyPath "$KEY" -authenticationKeyID "$ASC_KEY_ID" -authenticationKeyIssuerID "$ASC_ISSUER_ID"
}
send export || stop "내보내기"

# 4 내보낸 앱을 풀어 확인: 하나라도 아니면 올리지 않음
IPA=$(ls "$W"/export/*.ipa 2> /dev/null | head -1)
[ -n "$IPA" ] || stop "내보낸 앱이 없음"
mkdir "$W/open" && unzip -q "$IPA" -d "$W/open" || stop "풀기"
OPEN="$W/open/Payload/HisClass.app"
codesign --verify --strict "$OPEN" 2> /dev/null || stop "서명이 맞지 않음"
codesign -d --entitlements - --xml "$OPEN" > "$W/got.plist" 2> /dev/null
[ "$(val aps-environment "$W/got.plist")" = production ] || stop "알림 권한이 production 이 아님"
[ "$(val com.apple.developer.associated-domains:0 "$W/got.plist")" = applinks:goodmannerboy.github.io ] || stop "링크 권한이 없음(애플 App ID 의 Associated Domains 를 켰는지 볼 것)"
[ "$(val get-task-allow "$W/got.plist")" != true ] || stop "개발용 서명"
[ "$(val CFBundleIdentifier "$OPEN/Info.plist")" = io.github.goodmannerboy.hisclass ] || stop "앱 이름표(bundle id)"
[ "$(val CFBundleVersion "$OPEN/Info.plist")" = "$BUILD" ] || stop "묶음 번호"
if val hcBase "$OPEN/Info.plist" > /dev/null; then stop "시험 값이 남음"; fi
say "확인 끝: $(val CFBundleShortVersionString "$OPEN/Info.plist") ($BUILD) · 알림 production"

[ "$WHAT" = 올리기 ] || { say "확인만 하고 끝(올리지 않음)"; exit 0; }
send upload || stop "올리기"
say "올림: App Store Connect 의 TestFlight 에서 처리가 끝나면 보임"
