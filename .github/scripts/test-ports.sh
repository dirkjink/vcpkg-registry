#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2026 dirkjink
#
# SPDX-License-Identifier: BSD-3-Clause
#
# Installs every port as a user does, from the last commit of this registry,
# builds the project in test/<port>/ with it, runs the program app and compares
# its output with expected.txt. Ports that are not committed are not tested.
#
# Usage: VCPKG_ROOT=<vcpkg> .github/scripts/test-ports.sh <triplet> [<cmake option>...]

set -euo pipefail

triplet=$1
shift
# CMake and vcpkg on Windows do not know the paths of MSYS2.
native() { if command -v cygpath >/dev/null; then cygpath -m "$1"; else echo "$1"; fi; }

root=$(native "$(git rev-parse --show-toplevel)")
temp=$(mktemp -d)
trap 'rm -rf "$temp"' EXIT

for path in "$root"/ports/*/; do
  port=$(basename "$path")
  echo "== $port ($triplet)"
  if [ ! -d "$root/test/$port" ]; then
    echo "error: test/$port is missing" >&2
    exit 1
  fi
  work=$temp/$port
  cp -R "$root/test/$port" "$work"

  jq -n --arg port "$port" '{dependencies: [$port]}' >"$work/vcpkg.json"
  jq --arg repository "$root" --arg baseline "$(git -C "$root" rev-parse HEAD)" \
    --argjson packages "$(jq '.default | keys' "$root/versions/baseline.json")" \
    '.registries = [{kind: "git", $repository, $baseline, $packages}]' \
    "$root/test/vcpkg-configuration.json" >"$work/vcpkg-configuration.json"

  cmake -S "$(native "$work")" -B "$(native "$work")/build" -G Ninja -DCMAKE_BUILD_TYPE=Debug \
    -DCMAKE_TOOLCHAIN_FILE="$(native "$VCPKG_ROOT")/scripts/buildsystems/vcpkg.cmake" \
    -DVCPKG_TARGET_TRIPLET="$triplet" "$@"
  cmake --build "$(native "$work")/build"

  # On macOS, the debug information for backtraces is in the .dSYM directory.
  if [ "$(uname)" = Darwin ]; then
    dsymutil "$work/build/app"
  fi
  output=$("$work/build/app")
  echo "$output"
  grep -Eq -f <(grep -v '^#' "$work/expected.txt" | sed '/^$/d') <<<"$output" || {
    echo "error: the output does not match test/$port/expected.txt" >&2
    exit 1
  }
done
