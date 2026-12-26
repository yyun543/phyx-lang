# Compiler internals

The compiler is itself a Phyx project. Its directories mirror the data flow:

```text
source ─Lex─▶ tokens ─Parse─▶ ParsedModule ─Expand─▶ ModuleAst ─Check─▶ Tir ─Gen─▶ Wasm ─Encode─▶ .wasm
```

| Directory | Responsibility |
| --- | --- |
| `std/` | Standard library used by the compiler |
| `base/` | Strings, diagnostics, environments, and shared constants |
| `syntax/` | Lexer, parser, AST, and decimal float literals |
| `module/` | Module path resolution and parameterized-module expansion |
| `ir/` | Type table, checked IR (`Tir`), layout, and Wasm opcodes |
| `sema/` | Type checking, constant folding, and flow analysis (move and exclusivity) |
| `wasm/` | Wasm model, encoder, decoder, validator, and interpreter |
| `gen/` | `Tir` → Wasm and the heap runtime |
| `codegen/` | Shared skeleton for native backends |
| `backend/` | Wasm → RV32, including software floating-point lowering |
| `a64/`, `rv64/`, `x64/` | Wasm → AArch64, RV64, and x86-64 backends |
| `image/` | ELF, Mach-O, Multiboot containers and ad-hoc signing |
| `rv32/` | RV32 encoder, CPU emulator, and bus |
| `observe/`, `ref/` | Profiling, trap locations, and the reference interpreter |
| `tool/`, `sys/`, `driver/` | Formatter, manifest, dependency graph; host `Sys`; pipeline |
| `cli/` | The `phx` command |

Dependencies are layered as `std → base → front end → wasm → gen → targets →
observation and execution → tools and host → entry`. The compiler's `layers`
test enforces this rule; modules within one directory may form cycles.

## Data structures

Phyx has no recursive types, and the compiler follows the same design:

- Syntax trees live in pools of node enums; nodes refer to one another by
  integer index.
- A child list is a `(start, count)` pair into a side list.
- Names are interned integer symbols (`Strs`), and types are interned (`Tys`).
- Checker results are stored in side tables rather than written into AST nodes.
- There are no exceptions: fallible functions return `Result(i32, Errs)`, and
  callers use `try`.
- The compiler uses no closures and no Map/Set; it relies on `IntMap`, `StrMap`,
  and `[*]T` instead.

This keeps the compiler within the same memory-safety rules it provides to
users.

## Wasm driver protocol

The Wasm build of the compiler (`Main.phx`) exposes a driver used by the
playground and tests. It reads requests through `Host.peek` and `Host.recv` and
writes the response through `Host.send`. The first request contains four
little-endian words: flags (bit 0 compiles test blocks; bit 1 includes line
information), `stackBytes`, `maxPages`, and the number of files. Each file then
appears as two requests: its module name without `.phx`, followed by its
contents. The response is either `0` followed by the `.wasm` bytes, or `1`
followed by diagnostic text with one `file:line: message` per line. The browser
playground uses this protocol directly.

## Self-hosting

The complete toolchain is written in Phyx. The seed under `compiler/seed/` is
an RV32 image of it. `scripts/check-selfhost.sh` builds stage 1 from the seed,
then stages 2 and 3, and requires stage 2 and stage 3 to be identical. The test
suite under `lang/tests` is written in Phyx and runs with `phx test`.

## Where to look next

- `lang/spec/toolchain.md` for commands, the project manifest, and targets.
- `lang/compiler/README.md` for the directory map and data model.
- `lang/compiler/NOTES.md` for current implementation notes and limits.
