#!/usr/bin/env bash
# Install the published Maven repository for all three Android demos.
set -euo pipefail

version=0.5.1
digest=44728bde5132b2c875bb39f7090cfc6fc51b8400e02d0d7cae80240d5e90c188
root="$(cd "$(dirname "$0")/.." && pwd)"
target="$root/.inttegro/android/$version"
archive="inttegro-android-$version-maven.zip"
url="https://github.com/inttegro/inttegro-sdk-android/releases/download/v$version/$archive"

verify() {
  if command -v sha256sum >/dev/null; then
    echo "$digest  $archive" | sha256sum -c -
  else
    echo "$digest  $archive" | shasum -a 256 -c -
  fi
}

mkdir -p "$target"
cd "$target"
if [[ ! -f "$archive" ]] || ! verify; then
  temp="$(mktemp -d "$target/download.XXXXXXXX")"
  trap 'rm -f "$temp/$archive"; rmdir "$temp"' EXIT
  curl -fsSL --retry 3 "$url" -o "$temp/$archive"
  (cd "$temp" && verify)
  mv "$temp/$archive" "$archive"
fi
unzip -oq "$archive"
for module in inttegro-payments inttegro-android; do
  test -s "inttegro-maven/com/inttegro/$module/$version/$module-$version.aar"
done
