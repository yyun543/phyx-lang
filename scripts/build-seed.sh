#!/bin/sh
# Rebuild lang/compiler/seed/phx.bin with an existing phx binary.
#
#   PHX=/path/to/phx scripts/build-seed.sh
#
# Rebuilding the seed requires the self-hosted toolchain (a native phx built by
# scripts/build-phx.sh). If you changed the host interface (sys/Sys extern
# functions), follow the two-generation procedure in lang/compiler/seed/README.md
# before committing the new seed.
set -eu

. "$(dirname -- "$0")/lib.sh"

[ -n "${PHX:-}" ] || die "set PHX to a self-hosted phx binary (for example PHX=out/phx-x86_64-macos)"
[ -x "$PHX" ] || die "PHX is not executable: $PHX"

"$PHX" build "$COMPILER_DIR" --target rv32 --entry cli/Phx.main --ram 160 -o "$SEED"
printf 'rebuilt %s\n' "$SEED"
sha256 "$SEED"
