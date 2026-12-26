#!/bin/sh
# Run the negative compile tests: every project under lang/tests-reject/ must
# be rejected, and the diagnostic must mention the text in expect.txt.
#
#   scripts/check-rejects.sh [path-to-phx]
set -eu
. "$(dirname -- "$0")/lib.sh"

phx=${1:-${PHX:-}}
[ -n "$phx" ] || die "pass a phx binary or set PHX"
[ -x "$phx" ] || die "phx is not executable: $phx"

dir="$LANG_DIR/tests-reject"
[ -d "$dir" ] || die "missing reject test directory: $dir"

total=0
failed=0
for case_dir in "$dir"/*/; do
  [ -d "$case_dir" ] || continue
  case_dir=${case_dir%/}
  name=$(basename "$case_dir")
  expect_file="$case_dir/expect.txt"
  [ -f "$expect_file" ] || die "missing expect.txt in $case_dir"
  expected=$(cat "$expect_file")
  total=$((total + 1))
  set +e
  output=$("$phx" check "$case_dir" 2>&1)
  code=$?
  set -e
  if [ "$code" -eq 0 ]; then
    printf 'FAIL reject %s: compiled successfully, expected rejection\n' "$name" >&2
    failed=$((failed + 1))
    continue
  fi
  if ! printf '%s\n' "$output" | grep -Fq "$expected"; then
    printf 'FAIL reject %s: expected diagnostic containing "%s"\n%s\n' "$name" "$expected" "$output" >&2
    failed=$((failed + 1))
    continue
  fi
  printf 'ok   reject %s\n' "$name"
done

if [ "$failed" -gt 0 ]; then
  printf '%s of %s negative tests failed\n' "$failed" "$total" >&2
  exit 1
fi
printf '%s negative tests passed\n' "$total"
