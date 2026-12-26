# Compiler and toolchain development

Authoritative sources: `lang/compiler/README.md`, `lang/compiler/NOTES.md`,
`lang/spec/`, `lang/formal/obligations.md`. This file is the working checklist;
read the source files before changing behavior.

## Ground rules

- The compiler in `lang/compiler/` is **the only implementation** in the
  repository. Keep it self-hosted: no TypeScript/JavaScript/npm under `lang/`.
- The toolchain is layered; dependencies point in one direction:

  ```text
  std → base → front end (syntax, module, ir, sema) → wasm → gen
      → targets (rv32, a64, rv64, x64, backend, image)
      → observation/execution (observe, ref) → tools/host (tool, sys, driver)
      → entry (cli, Main, Host)
  ```

  Keep new code on the correct side; the compiler's own layering test enforces
  this. Same-directory modules may reference each other.
- Data flow is the directory guide:

  ```text
  source → Lex → Parse → Expand → Check → Tir → Gen → Wasm → Encode → .wasm
  ```

- Phyx has no recursive types. The compiler uses pools of enums plus integer
  indices, `(start, count)` child ranges, interned symbols (`base/Strs`), and
  interned types (`ir/Tys`). Do not introduce recursive TS-style objects.
- No exceptions: fallible functions return `base/Diag.Result` (`R.R`) and callers
  use `try`. Follow the existing error convention (`Diag.fail`, `Diag.ok`).
- Error messages are user-facing APIs. Match the diagnostic style: location,
  concrete values, and a fix. Update tests when wording changes intentionally.

## Directory map

| Directory | Responsibility |
| --- | --- |
| `std/` | Toolchain standard library (`Text`, `Result`, `IntMap`, `StrMap`, `Json`, `Bytes`, `Blake2s`, `Sha256`) |
| `base/` | Strings/interning, diagnostics, environments, code-area constants, semihosting constants, platform constants |
| `syntax/` | Tokens, lexer, AST, parser, decimal literal handling |
| `module/` | Module paths, `use` aliases, parameterized module expansion |
| `ir/` | Type table, checked IR (`Tir`), layout rules, Wasm opcodes |
| `sema/` | Constant folding, declarations, expression/statement checks, move/ownership/exclusivity flow, purity, numeric library expansion |
| `wasm/` | Wasm model, binary encode/decode, validator, interpreter, traps |
| `gen/` | `Tir` → Wasm and heap runtime |
| `codegen/` | Shared skeleton for native backends |
| `rv32/` | RV32 encoder, bus, ALU, CPU emulator, run helpers |
| `backend/` | Wasm → RV32 translation and software f32 lowering |
| `a64/`, `rv64/`, `x64/` | Wasm → AArch64/RV64/x86-64 translators |
| `image/` | ELF, Mach-O, Multiboot containers and ad-hoc signing |
| `observe/` | Symbolizer, profiler, trap-site reconstruction |
| `ref/` | Self-hosted reference interpreter |
| `tool/` | Formatter, manifest, dependency graph/doc helpers |
| `sys/` | Host `Sys` interface and semihosting wrappers |
| `cli/` | `phx` command implementation |
| `driver/` | Compilation pipeline wiring |
| `Host.phx`, `Main.phx` | Program host interface and Wasm compiler-driver entry |

## Common change recipes

### Add or change a language rule

1. Find the normative clause in `lang/spec/`; write the exact rule there first.
2. Implement checking in `sema/` (and/or representation in `syntax/`, `ir/`,
   `module/`) following existing naming and flow.
3. Implement codegen in `gen/`, and fix every backend affected (`wasm/`,
   `backend/`, `a64/`, `rv64/`, `x64/`). Do not assume one backend.
4. Add a positive test under `lang/tests/` (a `test "..."` block). For a rule
   that rejects programs, add `lang/tests-reject/<case>/Main.phx` and
   `expect.txt` with the diagnostic fragment.
5. Update `lang/formal/obligations.md` (spec reference, evidence, planned proof).
6. Update `lang/docs/en/` and `lang/docs/zh/`; update `CHANGELOG.md`.
7. Run `phx fmt`, `scripts/test.sh`, `scripts/verify.sh` (or the narrower gates
   while iterating). Rebuild the seed only if compiler output changed.

### Change a diagnostic

- Locate the exact construction in `sema/` or `cli/`; preserve the
  `file:line: message` format and locations.
- The message should state the concrete problem, involved values/names, and the
  fix. Do not replace a precise error with a generic `other`.
- Add/adjust tests; for rejection tests update `expect.txt` to a stable fragment.
- Cross-backend trap locations come from side tables; ensure line stamps still
  cover new statements and do not alter compiled bytes unexpectedly (tests
  compare bytes where specified).

### Change the host interface (`sys/Sys`)

`sys/Sys` has three extern functions: `call(op, blk)`, `ptr(buf)`, `dirent()`.
`Host.phx` has the program-facing nine extern functions (`recv`, `send`, `now`,
`random`, `log`, `peek`, `start`, `wait`, `take`). Do not casually change names or
counts; they are ABI.

If `sys/Sys` extern names/count change:

1. Implement in `sys/Sys.phx`, `base/Semihost.phx`, and the per-backend import
   bodies (`backend/Sysimp.phx`, `a64/`, `rv64/`, `x64/` as needed).
2. Update the host adapters used by tests/playground if applicable.
3. Rebuild **two generations** of the seed: old seed → gen 1 → gen 2 → gen 3,
   require gen 2 == gen 3; commit gen 2.
4. Rebuild native binaries; update `lang/compiler/seed/README.md` SHA-256 and
   byte count.
5. Update `lang/spec/abi.md`, tests, and documentation.

### Change the standard library

- Edit `lang/compiler/std/`; copy to `lang/tests/std/` with
  `scripts/sync-std.sh` (the compiler's test suite imports it).
- Keep `Int64.phx`/`Float64.phx` in `lang/library/`; they are copied to a
  project root by users and must stay independent root modules.
- Add tests in `lang/tests` or `skills/phyx/examples-std` as appropriate.
- Update `skills/phyx/references/standard-library.md` and both docs languages
  when public APIs change.

## Seed, native binaries, and fixed point

- The seed is produced by `scripts/build-seed.sh`:
  `phx build lang/compiler --target rv32 --entry cli/Phx.main --ram 160 -o ...`.
  Never hand-edit `seed/phx.bin`.
- `scripts/check-selfhost.sh <target>` builds stage 1 from the seed, then stage
  2 and stage 3, and requires stage 2 == stage 3. `scripts/test.sh` also checks
  that the committed seed equals a fresh build of the sources.
- After compiler source changes, rebuild the seed with a native `phx`, update the
  SHA-256 and size in `lang/compiler/seed/README.md`, and rerun
  `scripts/test.sh`.
- In CI and releases use the seed path, not `PHX_BOOTSTRAP`; the latter is a
  local development shortcut only.

## Compiler-driver protocol

`Main.phx` is used as a Wasm module by the playground and tests. Protocol:

1. Request 1: four little-endian words `flags` (bit 0 compile test blocks, bit 1
   line info), `stackBytes` (0 = default), `maxPages` (0 = default), `nfiles`.
2. For each file: request module name (no `.phx`), then source bytes.
3. One response: `0 + .wasm` or `1 + diagnostic text` (one `file:line: message`
   per line). Read/write uses `Host.peek/recv/send`.

Do not change this protocol without updating `web/scripts/playground-check.mjs`
and the skill; it is consumed by browser code.

## Performance and known limits

- No incremental compilation: each invocation parses all project files.
- No parallel `par` backend; `par` is specified order-independent, evaluated
  serially.
- Native `phx` embeds no WebAssembly engine; `engine` backend unavailable.
- Reference interpreter recursion limit is host-stack-bound (~600 levels);
  compiled backends get more depth.
- Debug locations are side tables; do not put them into generated bytes.
- `x86_64` bare metal has serial/exit but no file I/O, so it does not self-host.
- Avoid optimization work that changes observable bytes without updating golden
  tests/seed; performance changes need `BUDGET`-style evidence where present.

## Review checklist for compiler changes

- [ ] Spec updated if a rule changed; `lang/spec/conformance.md` updated.
- [ ] Positive and negative tests added.
- [ ] All backends tested (`scripts/test-backends.sh` or equivalent).
- [ ] Compiler self-checks; `phx fmt --check`.
- [ ] Seed rebuilt and hash updated if output/ABI changed.
- [ ] `lang/tests/std` synced after std changes.
- [ ] English and Chinese docs updated; changelog entry added.
- [ ] `lang/formal/obligations.md` updated.
