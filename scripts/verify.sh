#!/bin/sh
# Full verification for a host target: build, fixed point, and tests.
#
#   scripts/verify.sh [target]
set -eu

. "$(dirname -- "$0")/lib.sh"

target=${1:-$(host_target)}

"$ROOT/scripts/check-selfhost.sh" "$target"
PHX="$OUT_DIR/selfhost/phx-stage3" "$ROOT/scripts/test.sh" "$target"
"$ROOT/scripts/test-backends.sh" "$OUT_DIR/selfhost/phx-stage3"
"$ROOT/scripts/check-skills.sh" "$OUT_DIR/selfhost/phx-stage3"

printf '\nverify ok (%s)\n' "$target"
