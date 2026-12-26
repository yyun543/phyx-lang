#!/bin/sh
# Build a native, self-hosted phx for one target using only the RV32 seed.
#
#   scripts/build-phx.sh [target]
#
# target is one of: x86_64-macos aarch64-macos x86_64-linux aarch64-linux.
# With no target, the current host is used. The binary is written to
# out/phx-<target> (or $PHYX_OUT_DIR).
set -eu

. "$(dirname -- "$0")/lib.sh"

target=${1:-$(host_target)}
case "$target" in
  x86_64-macos | aarch64-macos | x86_64-linux | aarch64-linux) ;;
  *) die "unsupported release target: $target (expected x86_64-macos, aarch64-macos, x86_64-linux, or aarch64-linux)" ;;
esac

require_qemu
require_seed
output="$OUT_DIR/phx-$target"
build_native "$target" "$output"
printf 'built %s\n' "$output"
