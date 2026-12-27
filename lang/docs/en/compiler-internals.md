# Compiler internals

The Phyx compiler is itself a Phyx project. Its directory layout mirrors the
compiler pipeline:

```text
source → tokens → ParsedModule → ModuleAst → Tir → Wasm → .wasm
        Lex      Parse        Expand    Check  Gen    Encode
```

The same `Tir` can also feed a native target image. The diagrams below show the
artifact flow, the package layers, the AST/checker data model, and the Wasm
generation runtime. See [Architecture diagrams](architecture.md) for all 14
views.

## 1. Pipeline and packages

![Artifact dataflow and layered package diagram of the Phyx compiler](../assets/diagrams/02-phyx-compiler-dataflow-and-layered-dependencies.en.svg)

*Figure 02. `Lex → Parse → Expand → Check → Gen → Encode` produces the artifact
chain. The package view on the right enforces a one-way dependency direction.*

## 2. Frontend: tokens, AST, and module expansion

![AST object graph and artifact dataflow for the frontend](../assets/diagrams/03-frontend-syntax-and-module-expansion.en.svg)

*Figure 03. The artifact flow (`Source → Tokens[] → ParsedModule → Expanded`)
and the AST object graph. Syntax trees are stored in typed pools; names and types
are interned, and child lists live in side tables.*

Key properties:

- Tokens carry the byte range and kind; the parser produces a `ParsedModule`
  with a pooled AST rather than a tree of objects.
- A child list is a `(start, count)` pair into a side list, not a linked list.
- Names are interned integer symbols (`Strs`), and types are interned (`Tys`).
- Parameterized modules are expanded before checking; each instantiation gets
  its own module and type identity.
- Checker results are stored in side tables, not written back into AST nodes.

## 3. Checker: shared state and phases

![UML class diagram and activity diagram for the checker](../assets/diagrams/04-checker-type-system-and-declarations.en.svg)

*Figure 04. The checker's shared state and the declaration phases that build it.
`Decls` prevents use-before-declaration; `Flow` represents access paths and
overlap checks.*

The checker is built around one `State` value:

- `Strs` interns names, `Ast` holds the pooled syntax tree, `Tys` interns types,
  and `Tir` holds the checked program.
- `Decls` orders declarations into phases (types, structs, enums, globals,
  functions, instances, and so on) before bodies are checked.
- `Flow` represents an access path as a root plus steps
  (`STEP_FIELD`, `STEP_INDEX`, `STEP_ANY`) and decides whether two paths
  overlap. See [Memory model](memory-model.md) for the source-level rules.
- `Ctx` carries the current function, local frames, `moved` variables, and
  address-taken state used by flow and call checks.

Ownership, exclusive access, and purity are checked here rather than in AST
nodes; their state machine and decision tables are in
[Figure 05](architecture.md).

## 4. Wasm generation and runtime

![UML component diagram and allocator state machine for Wasm generation and runtime](../assets/diagrams/07-wasm-generation-and-runtime.en.svg)

*Figure 07. `gen/Gen` emits a `Wasm.Module`; `Validate` checks it, `Encode`
writes the binary, `Decode` reconstructs it, and `Interp` executes it. `Heap`
supplies the allocator runtime; `Trap` centralizes trap kinds.*

- `gen/Gen` lowers `Tir` to a flat Wasm module (one linear-memory space and a
  fixed runtime layout).
- `gen/Heap` injects the allocator runtime: 32 free-list heads at
  `stackTop + 4*k`, bump allocation above `stackTop + 128`, and `memory.grow`.
- `wasm/Validate` checks operand and control stacks before `Encode`.
- `wasm/Decode` is the round-trip path used by tests and tooling; `wasm/Interp`
  executes the same model.
- The byte-level layout and the Wasm ABI are in
  [Figure 06](architecture.md).

## 5. Cross-cutting data structures

Phyx has no recursive types, and the compiler follows the same design:

- Syntax trees live in pools of node enums; nodes refer to one another by
  integer index.
- A child list is a `(start, count)` pair into a side list.
- Names are interned (`Strs`); types are interned (`Tys`).
- Checker results are stored in side tables.
- There are no exceptions: fallible functions return `Result(i32, Errs)` and
  callers use `try`.
- The compiler uses no closures and no Map/Set; it relies on `IntMap`, `StrMap`,
  and `[*]T`.

This keeps the compiler within the same memory-safety rules it provides to
users.

## 6. Wasm driver protocol

The Wasm build of the compiler (`Main.phx`) exposes a driver used by the
playground and tests. It reads requests through `Host.peek` and `Host.recv` and
writes the response through `Host.send`. The first request contains four
little-endian words: flags (bit 0 compiles test blocks; bit 1 includes line
information), `stackBytes`, `maxPages`, and the number of files. Each file then
appears as two requests: its module name without `.phx`, followed by its
contents. The response is either `0` followed by the `.wasm` bytes, or `1`
followed by diagnostic text with one `file:line: message` per line. The browser
playground uses this protocol directly.

## 7. Self-hosting

The complete toolchain is written in Phyx. The seed under `compiler/seed/` is
an RV32 image of it. `scripts/check-selfhost.sh` builds stage 1 from the seed,
then stages 2 and 3, and requires stage 2 and stage 3 to be identical. The test
suite under `lang/tests` is written in Phyx and runs with `phx test`.

See [Targets and self-hosting](targets.md) for the target matrix, image
containers, fixed point, and seed rebuild procedure.

## Reference: directory map

| Directory | Responsibility |
| --- | --- |
| `std/` | Standard library used by the compiler |
| `base/` | Strings, diagnostics, environments, and shared constants |
| `syntax/` | Lexer, parser, AST, and decimal float literals |
| `module/` | Module path resolution and parameterized-module expansion |
| `ir/` | Type table, checked IR (`Tir`), layout, and Wasm opcodes |
| `sema/` | Type checker, constant folding, and flow analysis (ownership and access) |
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

Dependencies point in one direction: `std → base → front end (syntax, module, ir,
sema) → wasm → gen → targets → observation and execution → tools and host →
entry`. The compiler's `layers` test enforces this rule; modules in the same
directory may reference one another.

## Where to look next

- [Memory model](memory-model.md) — ownership, exclusivity, purity, and byte
  layout.
- [Toolchain](toolchain.md) — CLI commands, host boundary, and diagnostics.
- [Verification and testing](verification.md) — tests, backend matrix, and
  formal obligations.
- `lang/spec/toolchain.md` — normative command and target rules.
- `lang/compiler/README.md` — directory map and data model.
