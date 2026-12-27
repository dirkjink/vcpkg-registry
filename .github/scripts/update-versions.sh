#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2026 dirkjink
#
# SPDX-License-Identifier: BSD-3-Clause
#
# Enters the committed ports into the version files in versions/. Fails if a
# port was changed without a new version or "port-version".
#
# Usage: VCPKG_ROOT=<vcpkg> .github/scripts/update-versions.sh

set -euo pipefail

cd "$(git rev-parse --show-toplevel)"
"$VCPKG_ROOT/vcpkg" format-manifest ports/*/vcpkg.json
"$VCPKG_ROOT/vcpkg" --x-builtin-ports-root=./ports --x-builtin-registry-versions-dir=./versions \
  x-add-version --all --verbose
