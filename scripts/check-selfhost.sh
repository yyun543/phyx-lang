#!/bin/sh
# Verify the self-hosting fixed point for a native host target.
#
#   scripts/check-selfhost.sh [target]
#
# 1. The committed RV32 seed builds a native phx (stage 1).
# 2. stage 1 compiles the compiler with the same target (stage 2).
# 3. stage 2 compiles the compiler again (stage 3).
# 4. stage 2 and stage 3 must be byte-identical.
#
# The seed may lag behind the sources, so stage 1 and stage 2 are not required
# to match; the fixed point is stage 2 == stage 3. The generated binaries stay
# in out/selfhost/ for inspection.
set -eu

. "$(dirname -- "$0")/lib.sh"

target=${1:-$(host_target)}
case "$target" in
  x86_64-macos | aarch64-macos | x86_64-linux | aarch64-linux) ;;
  *) die "unsupported host target: $target" ;;
esac

work="$OUT_DIR/selfhost"
mkdir -p "$work"

if [ -n "${PHX_BOOTSTRAP:-}" ]; then
  # Development escape hatch: an already-native phx stands in for the
  # seed-built stage 1. Only stages 2 and 3 are compared.
  [ -x "$PHX_BOOTSTRAP" ] || die "PHX_BOOTSTRAP is not executable: $PHX_BOOTSTRAP"
  cp "$PHX_BOOTSTRAP" "$work/phx-stage1"
  chmod 755 "$work/phx-stage1"
  printf 'stage 1: supplied phx (%s)\n' "$PHX_BOOTSTRAP"
else
  require_qemu
  require_seed
  printf 'stage 1: seed -> native phx (%s)\n' "$target"
  build_native "$target" "$work/phx-stage1"
fi

printf 'stage 2: stage 1 -> phx\n'
build_with "$work/phx-stage1" "$target" "$work/phx-stage2"

printf 'stage 3: stage 2 -> phx\n'
build_with "$work/phx-stage2" "$target" "$work/phx-stage3"

if cmp -s "$work/phx-stage2" "$work/phx-stage3"; then
  printf 'fixed point ok: stage 2 == stage 3 (%s bytes)\n' "$(wc -c < "$work/phx-stage3" | tr -d ' ')"
else
  die "fixed point failed: stage 2 and stage 3 differ"
fi
