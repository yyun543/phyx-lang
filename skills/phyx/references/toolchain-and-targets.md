# Toolchain and targets

Official site: <https://phyx-lang.com/> · downloads: <https://phyx-lang.com/downloads/>
Repository: <https://github.com/yyun543/phyx-lang>

## Install

Prebuilt native binaries are at the official downloads page. The one-line
installer verifies `SHA256SUMS` and installs to `~/.local/bin`:

```sh
curl -fsSL https://phyx-lang.com/install.sh | sh
```

The VS Code extension `phyx-0.1.0.vsix` is on the same downloads page. Manual
archives: `phyx-aarch64-macos.tar.gz`, `phyx-x86_64-macos.tar.gz`,
`phyx-aarch64-linux.tar.gz`, `phyx-x86_64-linux.tar.gz`.

## Commands

```sh
phx check [dir] [--json]         # type-check, report all errors
phx build [dir] -o out.wasm [--target T] [--entry name] [--ram MiB]
phx test  [dir] [--backend B]    # run every test block
phx fmt   [dir] [--check]        # format or check
phx run   [dir] [--entry name] [--backend B] [int args...]
phx prof  [dir] [--entry name] [args...]
phx lock  [dir]                  # write dependency hashes to phx.json
phx deps  [dir] [--json]         # module graph and cycles
phx doc   [dir]                  # list pub signatures and doc comments
phx files [dir]                  # write phx.files
phx vm    [--ram MiB] image [args...]
```

Exit codes: `0` success; `1` code problem; `2` usage error. Diagnostics are
`file:line: message`; `--json` emits an array of objects.

Backends: `phyx` (reference interpreter), `interp` (Wasm interpreter), `rv32`
(translate to RV32 then emulate). The self-hosted native `phx` has no host Wasm
engine, so `--backend engine` is unavailable. `phx test` / `phx run` default to
`interp`. `phx run` prints the integer return; traps go to stderr as
`trap: kind | location`.

`phx run` and `phx test` cannot provide `Host.*`/`extern fn` imports. Running a
program with host calls needs a host adapter; the web playground provides the
compiler driver only and runs pure programs.

## Project layout and manifest

- One directory is one project; files are modules. Directory walking skips names
  starting with `.` and `node_modules`.
- `phx.json` fields (all optional, unknown fields are errors):
  - `entry`: default function for `run`/`prof`/native builds;
  - `stackBytes`: stack region size (default 65536);
  - `maxPages`: heap pages, each 64 KiB (default 256 = 16 MiB);
  - `deps`: directory → BLAKE2s-256 hash (sources vendored; `phx lock` writes);
  - `note`: human note.
- `phx.files`: newline-separated file list used when directory listing is
  unavailable (QEMU semihosting). `phx files <dir>` regenerates it.
- Standard library: copy `lang/compiler/std` to `<project>/std`, import
  `use Text = std/Text`. Optional `Int64.phx`/`Float64.phx` go in the project
  root from `lang/library/`.

## Targets

`phx build --target T`:

| Target | Output | Runs on |
| --- | --- | --- |
| `rv32` | flat image at `0x80000000` | QEMU `virt`, RISC-V semihosting |
| `aarch64` | flat AArch64 image | QEMU `virt` (`cortex-a57`), semihosting |
| `aarch64-linux` | static ELF64 | Linux / QEMU aarch64 |
| `aarch64-macos` | ad-hoc signed Mach-O | macOS arm64 |
| `rv64` | flat RV64 image | QEMU `virt`, RVA22 |
| `rv64-linux` | static ELF64 | Linux riscv64 |
| `x86_64` | Multiboot flat image | QEMU `q35`; serial/exit only, no file I/O |
| `x86_64-linux` | static ELF64 | Linux x86-64 |
| `x86_64-macos` | ad-hoc signed Mach-O | macOS x86-64, including Rosetta |

`--ram` sets guest linear memory in MiB (default 4); building `phx` itself needs
`--ram 160` and refuses values below 128. A native target build requires
`--entry` or `phx.json` `entry`. Bare-metal/semihosting limits: no directory
listing (use `phx.files`), no directory creation, arguments cannot contain
spaces, no `engine` backend. macOS images are ad-hoc signed; public
distribution needs Apple signing/notarization.

## Running RV32 images

```sh
qemu-system-riscv32 -M virt -m 1024M -display none -serial none -monitor none -bios none \
  -device loader,file=app.bin,addr=0x80000000,cpu-num=0 \
  -semihosting-config enable=on,target=native,arg=run,arg=-o,arg=...
phx vm --ram 16 image.bin 1 2 3
```

## Bootstrap seed and self-hosting

- `lang/compiler/seed/phx.bin` is the RV32 semihosting image of the complete
  toolchain and the only bootstrap input. It is a build artifact of the source
  tree and must match a fresh build byte-for-byte.
- Build native `phx` from the seed (QEMU required):

  ```sh
  scripts/build-phx.sh x86_64-macos   # or aarch64-macos, x86_64-linux, aarch64-linux
  ```

- Fixed-point proof:

  ```sh
  scripts/check-selfhost.sh <host-target>
  ```

  seed → stage 1 → stage 2 → stage 3; stage 2 and stage 3 must be identical.
  Stage 1 may differ if the seed lags sources. `scripts/test.sh` also verifies
  the committed seed matches the sources.
- Rebuild seed with an existing native `phx`:

  ```sh
  PHX=out/phx-x86_64-macos scripts/build-seed.sh
  ```

- Changing the host interface (`sys/Sys` extern function names/count) requires
  two generations: old seed → gen 1 → gen 2 → gen 3; require gen 2 == gen 3 and
  commit gen 2. Update the SHA-256 and byte count in
  `lang/compiler/seed/README.md`.

## Quickstart smoke checks

```sh
# documented workflow
phx check .
phx run . --entry Main.main
phx test .

# compiler/self-host tests
phx check lang/compiler
phx fmt --check lang/compiler
phx test lang/tests
scripts/check-rejects.sh out/phx-<target>
scripts/test-backends.sh out/phx-<target>
scripts/check-quickstart.sh out/phx-<target>
node scripts/check-docs.mjs
node skills/tests/check-skills.mjs out/phx-<target>
```

## Build the browser compiler Wasm

```sh
scripts/build-wasm.sh                   # seed -> out/phyxc.wasm
```

The output is the compiler driver for the web playground. The driver protocol is
in `lang/compiler/README.md`: a 4-word little-endian header (flags, stackBytes,
maxPages, nfiles), then each module name and source, then a response `0 + wasm`
or `1 + diagnostic text`.
