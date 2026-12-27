#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2026 dirkjink
#
# SPDX-License-Identifier: BSD-3-Clause
#
# Installs the ports as a user does, from the last commit of this registry,
# builds the programs in test/ with them and checks their backtraces. Changes
# that are not committed are not tested.
#
# Usage: VCPKG_ROOT=<vcpkg> .github/scripts/test-ports.sh <triplet> [<cmake option>...]
#        RUN=no builds the programs only, for another system.

set -euo pipefail

triplet=$1
shift
# CMake and vcpkg on Windows do not know the paths of MSYS2.
native() { if command -v cygpath >/dev/null; then cygpath -m "$1"; else echo "$1"; fi; }

root=$(native "$(git rev-parse --show-toplevel)")
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cp "$root"/test/* "$work"

jq --arg repository "$root" --arg baseline "$(git -C "$root" rev-parse HEAD)" \
  --argjson packages "$(jq '.default | keys' "$root/versions/baseline.json")" \
  '.registries = [{kind: "git", $repository, $baseline, $packages}]' \
  "$root/test/vcpkg-configuration.json" >"$work/vcpkg-configuration.json"

cmake -S "$(native "$work")" -B "$(native "$work")/build" -G Ninja -DCMAKE_BUILD_TYPE=Debug \
  -DCMAKE_TOOLCHAIN_FILE="$(native "$VCPKG_ROOT")/scripts/buildsystems/vcpkg.cmake" \
  -DVCPKG_TARGET_TRIPLET="$triplet" "$@"
cmake --build "$(native "$work")/build"
[ "${RUN:-yes}" = yes ] || exit 0

# On macOS, the library reads the debug information from the .dSYM directory.
if [ "$(uname)" = Darwin ]; then
  dsymutil "$work/build/use-c" "$work/build/use-cpp"
fi
for program in use-c use-cpp; do
  source=use.${program#use-}
  output=$("$work/build/$program")
  echo "$output"
  # The function, the file and a line
  grep -Eq "in main.*[/\\]${source/./\\.}:[0-9]+" <<<"$output" || {
    echo "error: $program does not find its own line" >&2
    exit 1
  }
done
