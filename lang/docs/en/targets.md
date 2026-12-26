# Targets and self-hosting

## Supported targets

`phx build --target T` produces a runnable image for:

| Target | Image | Runtime |
| --- | --- | --- |
| `rv32` | flat RV32 image at `0x80000000` | QEMU `virt`, RISC-V semihosting |
| `aarch64` | flat AArch64 image | QEMU `virt` with `cortex-a57`, semihosting |
| `aarch64-linux` | static ELF64 | Linux or QEMU aarch64 Linux |
| `aarch64-macos` | ad-hoc signed Mach-O | macOS arm64 |
| `rv64` | flat RV64 image | QEMU `virt`, RVA22 CPU |
| `rv64-linux` | static ELF64 | Linux riscv64 |
| `x86_64` | Multiboot flat image | QEMU `q35`; serial output and exit code only, no file I/O |
| `x86_64-linux` | static ELF64 | Linux x86-64 |
| `x86_64-macos` | ad-hoc signed Mach-O | macOS x86-64, including Rosetta |

`--ram` sets guest linear memory in MiB (default 4). Building `phx` itself
requires `--ram 160`; values below 128 are rejected with an explanatory message.
macOS images are ad-hoc signed. Public distribution requires Apple signing and
notarization, which 0.1.0 does not perform.

## Running an image

Bare-metal RV32 images use semihosting for file I/O and command-line arguments:

```sh
qemu-system-riscv32 -M virt -m 1024M -display none -serial none -monitor none -bios none \
  -device loader,file=app.bin,addr=0x80000000,cpu-num=0 \
  -semihosting-config enable=on,target=native,arg=run,arg=-o,arg=...
```

An RV32 image can also run on the built-in emulator:

```sh
phx vm --ram 16 image.bin 1 2 3
```

Semihosting arguments cannot contain spaces, and the guest cannot list
directories; projects therefore need a `phx.files` manifest.

## Bootstrapping from the seed

`lang/compiler/seed/phx.bin` is a semihosting RV32 image of the complete
toolchain, built with:

```sh
phx build lang/compiler --target rv32 --entry cli/Phx.main --ram 160 -o lang/compiler/seed/phx.bin
```

To build a native `phx` for a host target:

```sh
scripts/build-phx.sh x86_64-macos      # or aarch64-macos, x86_64-linux, aarch64-linux
```

The script runs the seed under QEMU. `qemu-system-riscv32` must be on `PATH`, or
its path can be supplied through `PHYX_QEMU`. The result is written to
`out/phx-<target>`.

## The fixed point

```sh
scripts/check-selfhost.sh <target>
```

1. The seed produces a native `phx` (stage 1).
2. Stage 1 compiles the compiler (stage 2).
3. Stage 2 compiles the compiler (stage 3).
4. Stage 2 and stage 3 must be byte-identical.

Stage 1 and stage 2 may differ when the seed lags behind the sources. The seed
is the bootstrap trust anchor and a build artifact of this source tree; the
self-hosted toolchain rebuilds it byte-for-byte. No second implementation is
required.

Changing the host interface (the `sys/Sys` extern functions) requires rebuilding
two generations. The sequence is old seed → stage 1 → stage 2 → stage 3, with
stage 2 and stage 3 identical; commit stage 2. See
`lang/compiler/seed/README.md` for details.

## Rebuilding the seed

With an existing native `phx`:

```sh
PHX=out/phx-x86_64-macos scripts/build-seed.sh
```

Update the SHA-256 recorded in the seed README. A seed that falls behind the
sources still compiles correctly; a fresh build simply produces different
bytes.

## Bootstrap artifact

`lang/compiler/seed/phx.bin` is the only bootstrap input. It contains the whole
self-hosted toolchain and can be rebuilt from this source tree with
`scripts/build-seed.sh`. Every other component — compiler, command line,
libraries, backends, emulator, formatter, profiler, and tests — is implemented in
Phyx.
