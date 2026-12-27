#!/usr/bin/env bash
# Build one self-contained MoonBit source file without changing src/guest_gen.
set -euo pipefail
if [ "$#" -ne 1 ] || [ ! -f "$1" ] || [[ "$1" != *.mbt ]]; then
  echo "usage: bash scripts/library.sh path/to/library.mbt" >&2
  exit 2
fi
ROOT=$(cd "$(dirname "$0")/.." && pwd)
WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT
mkdir -p "$WORK/src/mylib" "$WORK/src/abi"
cp "$1" "$WORK/src/mylib/library.mbt"
cd "$ROOT"
cp moon.mod "$WORK/"
cp src/abi/moon.pkg src/abi/*.mbt "$WORK/src/abi/"
printf 'pkgtype(kind: "library")\n' > "$WORK/src/mylib/moon.pkg"
(cd "$WORK" && moon info)

PKG=gyyyy6/moonbridge/mylib
moon run --target js src/cli -- \
  --gen "$WORK/generated" --bind "$PKG" --guest "$PKG" \
  --guest-out "$WORK/src/guest_gen" "$WORK/src/mylib/pkg.generated.mbti"
if ! grep -q 'def ' "$WORK/generated/moonbridge/gyyyy6__moonbridge__mylib.py"; then
  echo "no callable bindings generated; check pub declarations and skipped signatures" >&2
  exit 1
fi
(cd "$WORK" && moon build --target wasm --release --deny-warn)
GEN_OUT="$WORK/generated" \
LIBRARY_WASM="$WORK/_build/wasm/release/build/guest_gen/guest_gen.wasm" \
  bash scripts/wheel.sh --library
