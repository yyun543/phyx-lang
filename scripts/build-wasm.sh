#!/bin/sh
# Build the self-hosted phx compiler as a Wasm module. The result is a
# platform-neutral artifact; it needs no Node at runtime when loaded by a
# browser. The website playground uses this as its compiler.
#
#   scripts/build-wasm.sh [output]
#
# Default output: out/phyxc.wasm
set -eu

. "$(dirname -- "$0")/lib.sh"

output=${1:-$OUT_DIR/phyxc.wasm}

require_qemu
require_seed
mkdir -p "$(dirname -- "$output")"
build_wasm "$output"
printf 'built %s\n' "$output"
sha256 "$output"
