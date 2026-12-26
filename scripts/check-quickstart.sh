#!/bin/sh
# Replay the getting-started instructions exactly as a new user would:
# create Main.phx, then run check, run, test, and build from the project
# directory using "." as the project path.
#
#   scripts/check-quickstart.sh [path-to-phx]
set -eu
. "$(dirname -- "$0")/lib.sh"

phx=${1:-${PHX:-}}
[ -n "$phx" ] || die "pass a phx binary or set PHX"
[ -x "$phx" ] || die "phx is not executable: $phx"
case "$phx" in
  /*) ;;
  *) phx="$(CDPATH= cd -- "$(dirname -- "$phx")" && pwd)/$(basename -- "$phx")" ;;
esac
target=${PHYX_HOST_TARGET:-$(host_target)}

tmp=$(mktemp -d "${TMPDIR:-/tmp}/phyx-quickstart.XXXXXX")
trap 'rm -rf "$tmp"' EXIT

cat > "$tmp/Main.phx" <<'EOF'
// hello, world: the same value on every backend.
pub pure fn checksum(s: str) i32 {
  var sum = 0
  for c in s { sum += i32(c) }
  return sum
}

pub fn main() i32 {
  return checksum("hello, world")
}

test "hello, world" {
  assert(checksum("hello, world") == 1160)
}
EOF

(
  cd "$tmp"
  "$phx" check .
  result=$("$phx" run . --entry Main.main)
  [ "$result" = "1160" ] || die "phx run printed '$result', expected 1160"
  tested=$("$phx" test .)
  printf '%s\n' "$tested" | grep -Fq "1 passed, 0 failed" || die "phx test did not report 1 passed"
  "$phx" build . -o app.wasm
  "$phx" build . --target "$target" --entry Main.main -o app
  [ -s app.wasm ] || die "phx build did not create app.wasm"
  [ -s app ] || die "phx build did not create app (target $target)"
)

out=$("$phx" run "$LANG_DIR/examples/hello")
[ "$out" = "1160" ] || die "example hello printed '$out', expected 1160"
"$phx" test "$LANG_DIR/examples/hello" >/dev/null

printf 'quickstart commands ok (check, run, test, build wasm, build %s)\n' "$target"
