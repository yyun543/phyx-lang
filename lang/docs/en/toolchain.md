# Toolchain

`phx` is written in Phyx and built from the bootstrap seed.

## Commands

```sh
phx check [dir] [--json]        type-check; report every error
phx build [dir] -o out.wasm [--target T] [--entry name] [--ram MiB]
phx test  [dir] [--backend B]   run every test block
phx fmt   [dir] [--check]       format in place, or check formatting
phx run   [dir] [--entry name] [--backend B] [int args...]
phx prof  [dir] [--entry name] [args...]
phx lock  [dir]                 write dependency hashes to phx.json
phx deps  [dir] [--json]        module dependency graph and cycles
phx doc   [dir]                 print pub signatures and doc comments
phx files [dir]                 write phx.files
phx vm    [--ram MiB] image [args...]
```

Exit codes are `0` on success, `1` when the code has a problem, and `2` for
invalid usage.

`--backend` accepts `phyx` (the reference interpreter), `interp` (the
toolchain's Wasm interpreter), and `rv32` (translation to RV32 followed by
emulation). The native `phx` does not embed a WebAssembly engine, so
`--backend engine` is unavailable. `phx test` and `phx run` default to `interp`;
`phx run` prints the integer return value and reports a trap on stderr as
`trap: kind | location`.

## Diagnostics

Diagnostics use the form `file:line: message` and normally explain how to fix
the program rather than only what is wrong. `--json` emits a machine-readable
array.

Typical messages include:

- an unknown name with a close match (`did you mean ...`);
- a missing `mut` at the call site;
- an attempt to copy a `[*]T` with `let b = a`;
- overlapping `mut` arguments, naming both access paths;
- a function frame larger than the stack region, with both sizes and three
  possible remedies;
- Rust-style array syntax, with a suggestion to write `[N]T`.

## Project manifest

All fields in `phx.json` are optional; unknown fields are rejected.

```json
{
  "entry": "Main.main",
  "stackBytes": 65536,
  "maxPages": 256,
  "deps": { "std": "blake2s:…" }
}
```

The `note` field is allowed for human-readable remarks, since JSON has no
comments.

## Runtime model

- The stack region is fixed at compile time and checked at function entry.
  Frames larger than the entire stack region are rejected by the compiler.
- The heap serves `[*]T` only. It grows through `memory.grow` up to `maxPages`.
- Heap exhaustion raises an `unreachable` trap. A bare-metal program exits with
  status 129 and no further message.

## Observability

`phx prof` reports RV32 instruction counts per function and per line. Traps and
test failures include a location such as
`Main.f line 3 (called from Main.main line 9)`. Debug information is stored in
side tables and does not change the bytes of generated Wasm modules or native
images. See [Observability](observability.md).
