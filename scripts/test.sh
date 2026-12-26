#!/bin/sh
# Build a native phx for the host and run the Phyx-native test suite.
#
#   scripts/test.sh [target]
#   PHX=/path/to/phx scripts/test.sh   # use an existing binary
set -eu

. "$(dirname -- "$0")/lib.sh"

target=${1:-$(host_target)}

if [ -n "${PHX:-}" ]; then
  phx=$PHX
else
  require_qemu
  require_seed
  phx="$OUT_DIR/phx-$target"
  build_native "$target" "$phx"
fi
[ -x "$phx" ] || die "phx binary not found or not executable: $phx"

printf '== check compiler ==\n'
"$phx" check "$COMPILER_DIR"

printf '== format check ==\n'
for dir in "$COMPILER_DIR" "$LANG_DIR/tests" "$LANG_DIR/examples"/*; do
  [ -d "$dir" ] || continue
  "$phx" fmt --check "$dir"
done

printf '== std copy is in sync ==\n'
if ! diff -r "$COMPILER_DIR/std" "$LANG_DIR/tests/std" >/dev/null 2>&1; then
  die "lang/tests/std differs from lang/compiler/std; run scripts/sync-std.sh"
fi

printf '== seed matches sources ==\n'
mkdir -p "$OUT_DIR"
"$phx" build "$COMPILER_DIR" --target rv32 --entry cli/Phx.main --ram 160 -o "$OUT_DIR/seed-check.bin" >/dev/null
if ! cmp -s "$OUT_DIR/seed-check.bin" "$SEED"; then
  die "lang/compiler/seed/phx.bin does not match the current sources; rebuild it (scripts/build-seed.sh) and update the SHA-256 in seed/README.md"
fi

printf '== language tests ==\n'
"$phx" test "$LANG_DIR/tests"

printf '== negative compile tests ==\n'
"$ROOT/scripts/check-rejects.sh" "$phx"

printf '== examples ==\n'
for example in "$LANG_DIR"/examples/*; do
  [ -d "$example" ] || continue
  "$phx" test "$example"
done

printf '== getting-started commands ==\n'
"$ROOT/scripts/check-quickstart.sh" "$phx"
