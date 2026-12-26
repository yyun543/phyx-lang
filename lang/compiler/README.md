# phyxc — the Phyx compiler and `phx` command

This directory contains the whole Phyx toolchain, written in Phyx:
lexer, parser, module expansion, type checker, Wasm code generator, Wasm encoder,
decoder, validator, and interpreter, the `phx` command, the formatter and
manifest tools, the RV32/AArch64/RV64/x86-64 backends, executable containers
(ELF, Mach-O, Multiboot), the RV32 emulator, the profiler, the reference
interpreter, and the host interface `sys/Sys`.

It is a Phyx project itself, so there is no other implementation of the
language in this repository.

## Build from the seed

The only bootstrap input is `seed/phx.bin`, a flat RV32 image. With QEMU:

```sh
scripts/build-phx.sh x86_64-linux     # pick your host target
./out/phx-x86_64-linux --help
```

`scripts/check-selfhost.sh <target>` proves the fixed point: the seed builds a
native `phx`, that `phx` compiles this directory, and the next generation
compiles it again to identical bytes. See `seed/README.md` for the seed,
`--ram` requirements, and the two-generation procedure when the host interface
changes.

## Layout

Directories follow the data flow, not language features. Each stage reads one
kind of data and writes another; no mutable state is shared between stages.

```text
source ─Lex─▶ tokens ─Parse─▶ ParsedModule ─Expand─▶ ModuleAst ─Check─▶ Tir ─Gen─▶ Wasm ─Encode─▶ .wasm
```

| Directory | Contents |
| --- | --- |
| `std/` | Standard library used by the toolchain: `Text`, `Result`, `IntMap`, `StrMap`, `Json`, `Bytes`, `Blake2s`, `Sha256`. |
| `base/` | Shared by stages: `Strs` string interning, `Diag` errors and Result, `Env` target environments, `CodeArea`, `Semihost`, platform constants. |
| `syntax/` | `Ast`, `Lex`, `Parse`, `Decimal` (decimal float literals). |
| `module/` | `Expand`: parameterized module instantiation, `use` alias elimination, module paths. |
| `ir/` | `Tys` (type table), `Tir` (checked program), `Layout` (memory layout), `Ops` (Wasm opcodes). |
| `sema/` | Type checking: constant folding, types, expressions, statements and `match`, flow analysis (move, exclusivity, overwrite). |
| `wasm/` | Wasm module model and processing: `Model`, `Code`, `Trap`, `Encode`, `Decode`, `Validate`, `Interp`. |
| `gen/` | `Tir` → Wasm: `Gen` code generation and the heap runtime. |
| `rv32/` | RV32 target low level: `Isa` encoding, `Abi`, `Alu`, `Bus`, `Cpu` emulator, `Run`. |
| `codegen/` | Skeleton shared by the processor backends: `Buf`, `State`, `Ctl`, `Module`; each backend provides its `Isa`, `Emit`, `Frame`, `Func`, `Num`. |
| `backend/` | Wasm → RV32: `Translate`, `Lower` (software float), `Func`, `Num`, `Runtime`, `Frame`, `Sysimp`, `F32Src`. |
| `a64/` | Wasm → AArch64 (`aarch64`, `aarch64-linux`, `aarch64-macos`); bare metal via semihosting, Linux syscalls, or macOS libSystem. |
| `rv64/` | Wasm → RV64 (`rv64`, `rv64-linux`), RVA22 baseline. |
| `x64/` | Wasm → x86-64 (`x86_64`, `x86_64-linux`, `x86_64-macos`); Multiboot bare metal, Linux, and macOS through libSystem. |
| `image/` | Executable containers: `Elf`, `Multiboot`, `MachO`, `CodeSign`. |
| `observe/`, `ref/` | Profiling and trap locations; reference interpreter. |
| `tool/`, `sys/`, `driver/` | Formatter, manifest, dependency graph; host interface `Sys`; pipeline. |
| `cli/` | The `phx` command. |
| `Host.phx`, `Main.phx` | Host interface used by the Wasm driver; programmatic driver entry. |

Dependencies point in one direction; the compiler enforces the layering with
its own test suite (`std → base → front end (syntax, module, ir, sema) → wasm →
gen → targets → observation and execution → tools and host → entry`). Modules
in the same directory may reference each other.

## Data model

Phyx has no recursive types, so:

- **Trees live in pools.** Each node kind is a `[*]Enum` array; nodes refer to
  each other by integer index. A child list is a `(start, n)` pair into `lists`.
- **Names are symbols.** Identifiers, string literals, and path segments are
  `i32` values in `Strs`; equal bytes mean the same symbol.
- **Types are interned.** `Tys` stores each type once; equal type numbers mean
  equal types.
- **Side tables replace annotations.** Checker results are stored by slot,
  function number, and module variable number, not written into the AST.
- **No exceptions.** Fallible functions return `Result(i32, Errs)` and callers
  use `try`.
- **No closures, no Map/Set.** Use `IntMap`, `StrMap`, and `[*]T`.
- **Recursion depth.** Parsing and checking recurse on expression nesting. The
  default stack is 64 KiB; `phx.json` can raise `stackBytes`. The reference
  interpreter caps recursion at about 600 levels, so large inputs run in the
  compiled backends.

## Programmatic driver protocol (`Main.phx`)

The Wasm build of the compiler exposes a driver used by the playground and
tests. It reads requests with `Host.peek` / `Host.recv` and answers with
`Host.send`:

1. First request: four little-endian words — `flags` (bit 0: compile test
   blocks; bit 1: include line information), `stackBytes` (0 = default),
   `maxPages` (0 = default), `nfiles`.
2. Then two requests per file: module name (relative to the project root,
   without `.phx`), then file contents.
3. One response: first byte 0 followed by the `.wasm`, or first byte 1
   followed by diagnostic text, one per line `file:line: message`.

## Style

- Comments explain *why*; `phx fmt` leaves the sources unchanged.
- Use the same vocabulary as the documented pipeline (`checkStmt`, `parseExpr`,
  …).
- Phyx keywords (`mut`, `pub`, `pure`, `extern`, `type`, …) cannot be field
  names; the convention is a prefix: `isMut`, `isPub`, `isPure`, `isExtern`,
  `ty`.
