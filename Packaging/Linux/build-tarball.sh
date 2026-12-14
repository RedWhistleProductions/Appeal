#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
VERSION="$(tr -d '\r\n' < "$ROOT/VERSION")"
OUTPUT="${1:-$ROOT/Dist/Linux-Release-$VERSION-$(date +%Y%m%d-%H%M%S)}"
cd "$ROOT"
make -f Makefile
# All native component binaries must already be built; missing binaries fail closed.
python3 Packaging/Build_Packages.py --platform linux --output "$OUTPUT"
echo "Created portable runtime and component packages in $OUTPUT"
