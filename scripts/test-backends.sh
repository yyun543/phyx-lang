#!/bin/sh
# Run the Phyx-native test suite on every self-hosted backend.
#
#   scripts/test-backends.sh [path-to-phx]
set -eu
. "$(dirname -- "$0")/lib.sh"

phx=${1:-${PHX:-}}
[ -n "$phx" ] || die "pass a phx binary or set PHX"
[ -x "$phx" ] || die "phx is not executable: $phx"

for backend in phyx interp rv32; do
  printf '\n== backend: %s ==\n' "$backend"
  "$phx" test "$LANG_DIR/tests" --backend "$backend"
done
