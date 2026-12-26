# The `phx` toolchain

## Commands

```sh
phx check [dir] [--json]                 type-check, report every error
phx build [dir] -o out.wasm [--target T] [--entry name] [--ram MiB]
phx test  [dir] [--backend B]            run every test block
phx fmt   [dir] [--check]                format (or check formatting)
phx run   [dir] [--entry name] [--backend B] [integer arguments...]
phx prof  [dir] [--entry name] [arguments...]   RV32 instruction profile
phx lock  [dir]                          update dependency hashes in phx.json
phx deps  [dir] [--json]                 module dependency graph and cycles
phx doc   [dir]                          list pub signatures with comments
phx files [dir]                          write phx.files
phx vm    [--ram MiB] image [arguments...]   run an RV32 image
```

Exit codes: 0 success, 1 the code has a problem, 2 wrong usage. Diagnostics are
`file:line: message` lines; `--json` produces a machine-readable array.
No network access, no package manager, no version solver.

Backends for `test`, `run`, and the playground: `phyx` (reference interpreter),
`interp` (the toolchain's Wasm interpreter), `rv32` (translated to RV32 and
run on the emulator). The self-hosted native `phx` does not embed a WebAssembly
engine, so `--backend engine` is not available there.

## Project manifest `phx.json`

All fields are optional; unknown fields are an error. `note` exists because
JSON has no comments.

```json
{
  "entry": "Main.main",
  "stackBytes": 65536,
  "maxPages": 256,
  "deps": { "std": "blake2s:…" }
}
```

- `entry` — default function for `run` and `prof`.
- `stackBytes` — size of the stack region; a function whose locals exceed the
  whole stack is rejected at compile time.
- `maxPages` — maximum heap pages (64 KiB each).
- `deps` — directory → BLAKE2s-256 hash of every `.phx` under it; a mismatch
  refuses to compile and shows both hashes. Sources are vendored; nothing is
  downloaded.

`phx.json` cannot express a package manager; a dependency is a directory in
the project.

## Targets

Targets accepted by `build --target`:

```text
rv32  aarch64  aarch64-linux  aarch64-macos
rv64  rv64-linux
x86_64  x86_64-linux  x86_64-macos
```

`x86_64` bare metal is a Multiboot image without file I/O and cannot self-host.
The macOS targets are ad-hoc signed; distribution outside a local machine
requires signing and notarization, which 0.1.0 does not do.

## Bootstrap and self-hosting

- The bootstrap seed `compiler/seed/phx.bin` is an RV32 semihosting image of
  the toolchain. Under QEMU it builds a native `phx` for a host target.
- `scripts/check-selfhost.sh <target>` proves the fixed point: seed → stage 1;
  stage 1 → stage 2; stage 2 → stage 3; stage 2 and stage 3 must be identical.
  Stage 1 may differ if the seed lags the sources.
- Rebuild the seed with `scripts/build-seed.sh` using a native `phx`; changing
  `sys/Sys` imports requires two generations (see `seed/README.md`).
- `lang/tests` is a Phyx project; `phx test lang/tests` runs its `test` blocks.
  Negative compile tests live in `lang/tests-reject/`; see
  `lang/docs/verification.md`.

## Distribution (0.1.0)

Release artifacts are native `phx` binaries for macOS and Linux on x86-64 and
arm64, the platform-neutral RV32 seed, and the VS Code extension `.vsix`.
The website's playground uses a Wasm build of the compiler
(`scripts/build-wasm.sh`) and a browser-side runner; the site tooling is not
part of the language runtime.

## Known limits in 0.1.0

No LSP, no completion, no incremental compiler, no Windows native target, no
package registry, no parallel `par` backend, no `isize`, `i128`, `f16`, and no
`char` arithmetic. `f32`→`i64`/`u64` conversion is supported; `f64` is a library.
