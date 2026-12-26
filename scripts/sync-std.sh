#!/bin/sh
# Copy the toolchain standard library into lang/tests so the test project can
# import "std/Text" and friends without a package manager. Run this after
# changing lang/compiler/std.
set -eu
. "$(dirname -- "$0")/lib.sh"

rm -rf "$LANG_DIR/tests/std"
cp -R "$COMPILER_DIR/std" "$LANG_DIR/tests/std"
find "$LANG_DIR/tests/std" -name '.DS_Store' -delete
printf 'synced %s -> %s\n' "$COMPILER_DIR/std" "$LANG_DIR/tests/std"
