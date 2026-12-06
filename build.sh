#!/usr/bin/env bash
set -euo pipefail

root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
case "${1:-}" in
    3.14) version=${3:-2.4.6} ;;
    3.15) version=${3:-2.5.5} ;;
    *) echo "Usage: bash build.sh {3.14|3.15} {arm64_v8a|x86_64} [numpy-version]" >&2; exit 2 ;;
esac
case "$1:$version" in
    3.14:2.4.6|3.14:2.5.5|3.15:2.5.5) ;;
    *) echo "Unsupported CPython $1 and NumPy $version combination" >&2; exit 2 ;;
esac
case "${2:-}" in
    arm64_v8a|x86_64) arch=$2 ;;
    *) echo "Specify arm64_v8a or x86_64" >&2; exit 2 ;;
esac
test -d "${ANDROID_HOME:?Set ANDROID_HOME}/ndk/27.3.13750724"

work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
cd "$work"
source_archive="numpy-$version.tar.gz"
curl --fail --silent --show-error --location --retry 3 \
    "https://files.pythonhosted.org/packages/source/n/numpy/$source_archive" --output "$source_archive"
awk -v file="$source_archive" '$2 == file { print; found = 1 } END { exit !found }' \
    "$root/sources.sha256" | sha256sum --check
tar -xzf "$source_archive"

export ANDROID_API_LEVEL=26
export CIBW_CONFIG_SETTINGS="setup-args=-Dblas=none setup-args=-Dlapack=none setup-args=-Dallow-noblas=true setup-args=--cross-file=$root/long-double.ini"
python_tag="cp${1//./}"
uvx --from cibuildwheel==4.3.5 cibuildwheel \
    --only "$python_tag-android_$arch" --config-file "$root/cibuildwheel.toml" \
    --output-dir "$root/dist" "numpy-$version"

cd "$root/dist"
wheel="numpy-$version-$python_tag-$python_tag-android_26_$arch.whl"
python3 "$root/verify_wheel.py" "$wheel"
sha256sum "$wheel" > "$wheel.sha256"
