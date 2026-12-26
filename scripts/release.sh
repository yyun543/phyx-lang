#!/bin/sh
# Build the v0.1.0 release artifacts:
#   - native phx binaries for macOS and Linux on x86-64 and arm64,
#   - the platform-neutral RV32 seed,
#   - SHA-256SUMS for download verification.
#
#   scripts/release.sh [version]
#
# The VS Code extension is packaged separately with scripts/package-vsix.sh
# (it needs Node for vsce; the language artifacts do not).
set -eu

. "$(dirname -- "$0")/lib.sh"

version=${1:-0.1.0}
dist="$ROOT/dist/v$version"
rm -rf "$dist"
mkdir -p "$dist"

if [ -n "${PHX_BOOTSTRAP:-}" ]; then
  [ -x "$PHX_BOOTSTRAP" ] || die "PHX_BOOTSTRAP is not executable: $PHX_BOOTSTRAP"
else
  require_qemu
  require_seed
fi

targets="x86_64-macos aarch64-macos x86_64-linux aarch64-linux"
for target in $targets; do
  printf '\n== %s ==\n' "$target"
  output="$OUT_DIR/phx-$target"
  if [ -n "${PHX_BOOTSTRAP:-}" ]; then
    build_with "$PHX_BOOTSTRAP" "$target" "$output"
  else
    build_native "$target" "$output"
  fi
  archive="$dist/phyx-$target.tar.gz"
  mkdir -p "$dist/pkg/$target"
  cp "$output" "$dist/pkg/$target/phx"
  cp "$ROOT/LICENSE" "$dist/pkg/$target/LICENSE"
  cp "$ROOT/README.md" "$dist/pkg/$target/README.md"
  chmod 755 "$dist/pkg/$target/phx"
  tar -C "$dist/pkg/$target" -czf "$archive" phx LICENSE README.md
  rm -rf "$dist/pkg/$target"
done
rmdir "$dist/pkg" 2>/dev/null || true

printf '\n== seed ==\n'
cp "$SEED" "$dist/phx-seed-rv32.bin"

cp "$ROOT/scripts/install.sh" "$dist/install.sh"
chmod 755 "$dist/install.sh"

(cd "$dist" && sha256 phyx-*.tar.gz phx-seed-rv32.bin > SHA256SUMS)

printf '\nrelease artifacts in %s\n' "$dist"
ls -l "$dist"
