#!/bin/sh
# Install a Phyx release binary.
#
#   curl -fsSL https://raw.githubusercontent.com/yyun543/phyx-lang/main/scripts/install.sh | sh
#   PHYX_VERSION=0.1.0 PHYX_INSTALL_DIR=/usr/local/bin sh scripts/install.sh
#
# Supported hosts: macOS and Linux, x86-64 and arm64. The archive and SHA256SUMS
# are downloaded from GitHub Releases; the checksum is verified before install.
set -eu

VERSION=${PHYX_VERSION:-0.1.0}
REPO=${PHYX_REPO:-yyun543/phyx-lang}
BASE=${PHYX_BASE_URL:-https://github.com/$REPO/releases/download/v$VERSION}
INSTALL_DIR=${PHYX_INSTALL_DIR:-$HOME/.local/bin}

os=$(uname -s)
arch=$(uname -m)
case "$os:$arch" in
  Darwin:x86_64) target=x86_64-macos ;;
  Darwin:arm64) target=aarch64-macos ;;
  Linux:x86_64) target=x86_64-linux ;;
  Linux:aarch64 | Linux:arm64) target=aarch64-linux ;;
  *)
    printf 'phyx: unsupported host %s %s (supported: macOS/Linux on x86-64 or arm64)\n' "$os" "$arch" >&2
    exit 1
    ;;
esac

need() {
  command -v "$1" >/dev/null 2>&1 || {
    printf 'phyx: needed command not found: %s\n' "$1" >&2
    exit 1
  }
}
need curl
need tar

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT

archive="phyx-$target.tar.gz"
printf 'Downloading %s from v%s...\n' "$archive" "$VERSION"
curl -fL "$BASE/$archive" -o "$tmp/$archive"
curl -fL "$BASE/SHA256SUMS" -o "$tmp/SHA256SUMS"

expected=$(grep " $archive\$" "$tmp/SHA256SUMS" || true)
[ -n "$expected" ] || {
  printf 'phyx: %s is not listed in SHA256SUMS\n' "$archive" >&2
  exit 1
}
if command -v sha256sum >/dev/null 2>&1; then
  (cd "$tmp" && printf '%s\n' "$expected" | sha256sum -c -)
else
  (cd "$tmp" && printf '%s\n' "$expected" | shasum -a 256 -c -)
fi

tar -xzf "$tmp/$archive" -C "$tmp"
mkdir -p "$INSTALL_DIR"
install -m 755 "$tmp/phx" "$INSTALL_DIR/phx"
printf 'Installed %s/phx\n' "$INSTALL_DIR"
case ":$PATH:" in
  *":$INSTALL_DIR:"*) ;;
  *) printf 'Note: add %s to PATH to run phx directly.\n' "$INSTALL_DIR" ;;
esac
