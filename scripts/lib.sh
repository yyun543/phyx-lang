#!/bin/sh
# Shared helpers for Phyx operator scripts.
# Source this file; do not execute it directly.

set -eu

# Resolve the repository root from this script's location.
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
LANG_DIR="$ROOT/lang"
COMPILER_DIR="$LANG_DIR/compiler"
SEED="$COMPILER_DIR/seed/phx.bin"
OUT_DIR="${PHYX_OUT_DIR:-$ROOT/out}"

die() {
  printf 'error: %s\n' "$*" >&2
  exit 1
}

# The semihosting command line is a comma-separated list without spaces, so a
# repository path containing a space cannot be passed to QEMU this way.
case "$ROOT" in
  *" "*) die "the repository path contains a space; QEMU semihosting arguments cannot carry it: $ROOT" ;;
esac

find_qemu() {
  if command -v qemu-system-riscv32 >/dev/null 2>&1; then
    command -v qemu-system-riscv32
    return 0
  fi
  for candidate in /usr/local/bin/qemu-system-riscv32 /opt/homebrew/bin/qemu-system-riscv32; do
    if [ -x "$candidate" ]; then
      printf '%s\n' "$candidate"
      return 0
    fi
  done
  return 1
}

require_qemu() {
  QEMU=$(find_qemu) || die "qemu-system-riscv32 not found.
Install QEMU and make sure qemu-system-riscv32 is on PATH, or set PHYX_QEMU to its path.
  macOS:  brew install qemu
  Debian: sudo apt-get install qemu-system-misc
  Fedora: sudo dnf install qemu-system-riscv"
  if [ -n "${PHYX_QEMU:-}" ]; then
    QEMU=$PHYX_QEMU
  fi
  export QEMU
}

require_seed() {
  [ -f "$SEED" ] || die "bootstrap seed not found: $SEED"
}

# Map uname to one of the native Phyx target names.
host_target() {
  os=$(uname -s)
  arch=$(uname -m)
  case "$os:$arch" in
    Darwin:x86_64) printf 'x86_64-macos\n' ;;
    Darwin:arm64) printf 'aarch64-macos\n' ;;
    Linux:x86_64) printf 'x86_64-linux\n' ;;
    Linux:aarch64 | Linux:arm64) printf 'aarch64-linux\n' ;;
    *) die "unsupported host: $os $arch (supported: macOS/Linux on x86_64 or arm64)" ;;
  esac
}

# Usage: run_seed <phx args...>
# Runs the bootstrap seed under QEMU with the compiler source directory as cwd.
# The caller must have called require_qemu and require_seed first.
run_seed() {
  (
    cd "$COMPILER_DIR"
    # shellcheck disable=SC2086
    "$QEMU" \
      -M virt -m 1024M -display none -serial none -monitor none -bios none \
      -device "loader,file=seed/phx.bin,addr=0x80000000,cpu-num=0" \
      -semihosting-config "enable=on,target=native$(printf ',arg=%s' "$@")"
  )
}

# Build a native phx from the seed.
# Usage: build_native <target> <output>
build_native() {
  target=$1
  output=$2
  mkdir -p "$(dirname -- "$output")"
  run_seed build . --target "$target" --entry cli/Phx.main --ram 160 -o "$output"
  chmod 755 "$output"
}

# Build a Wasm module from the seed (used by the playground).
# Usage: build_wasm <output>
build_wasm() {
  output=$1
  mkdir -p "$(dirname -- "$output")"
  run_seed build . --entry cli/Phx.main -o "$output"
}

# Build a native phx with an existing (already native) phx binary.
# Usage: build_with <phx> <target> <output>
build_with() {
  phx=$1
  target=$2
  output=$3
  mkdir -p "$(dirname -- "$output")"
  "$phx" build "$COMPILER_DIR" --target "$target" --entry cli/Phx.main --ram 160 -o "$output"
  chmod 755 "$output"
}

sha256() {
  if command -v sha256sum >/dev/null 2>&1; then
    sha256sum "$@"
  else
    shasum -a 256 "$@"
  fi
}
