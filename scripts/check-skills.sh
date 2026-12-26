#!/bin/sh
# Validate the Phyx agent skill and its runnable examples.
#
#   scripts/check-skills.sh [path-to-phx]
set -eu
. "$(dirname -- "$0")/lib.sh"

phx=${1:-${PHX:-}}
[ -n "$phx" ] || die "pass a phx binary or set PHX"
[ -x "$phx" ] || die "phx is not executable: $phx"
node "$ROOT/skills/tests/check-skills.mjs" "$phx"
