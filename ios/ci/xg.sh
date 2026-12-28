# 프로젝트 만드는 도구(XcodeGen). brew 에는 인텔용 완성본이 없어 그 자리에서 통째로 조립하느라 오래 걸림
# → 만든 곳이 내놓은 완성본을 받아 지문을 맞춰 보고 씀. run.sh 와 release.sh 가 불러 씀(ios 폴더에서)
XG_VER=2.49.1
XG_SUM=85a9fc411a8d0c1679093b9cd56f6cc4d6b360758eb8a0819cc730e10730f63b
xg() {
  local dir="$PWD/../xg" bin
  if [ ! -d "$dir/in" ]; then
    mkdir -p "$dir"
    curl -fsSL --retry 3 --max-time 120 -o "$dir/x.zip" "https://github.com/yonaskolb/XcodeGen/releases/download/$XG_VER/xcodegen.zip" || return 1
    echo "$XG_SUM  $dir/x.zip" | shasum -a 256 -c - || return 1
    unzip -qo "$dir/x.zip" -d "$dir/in" || return 1
  fi
  bin=$(find "$dir/in" -type f -name xcodegen -path '*bin*' | head -1)
  [ -n "$bin" ] || bin=$(find "$dir/in" -type f -name xcodegen | head -1)
  [ -n "$bin" ] || { echo "받은 묶음에 xcodegen 이 없음"; find "$dir/in" | head; return 1; }
  chmod +x "$bin"
  "$bin" "$@"
}
