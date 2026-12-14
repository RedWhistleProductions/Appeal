#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
VERSION="$(tr -d '\r\n' < "$ROOT/VERSION")"
OUTPUT="${1:-$ROOT/Dist/Linux-Release-$VERSION-$(date +%Y%m%d-%H%M%S)}"
bash "$ROOT/Packaging/Linux/build-tarball.sh" "$OUTPUT"
python3 "$ROOT/Packaging/Linux/Build_Deb.py" "$OUTPUT"
