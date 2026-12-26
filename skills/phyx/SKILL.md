---
name: phyx
description: >-
  Develop, review, test, build, or debug Phyx programs (.phx, phx.json, phx
  check/build/test/fmt/run) and change the self-hosted Phyx compiler/toolchain.
  Use for language work, standard-library usage, targets, host interfaces,
  self-hosting, conformance tests, and formal-verification obligations. Covers
  value semantics, second-class references, exclusive access, [*]T ownership,
  purity, deterministic par, diagnostics, and release verification.
license: MIT
---

# Phyx

Phyx is a compact, memory-safe, self-hosted systems language designed for people
and AI. Its defining ideas:

- **Value semantics**: structs, enums, and fixed arrays copy on assignment.
- **Second-class references**: slices `[]T`/`str` and `mut` parameters live only
  inside one call; they cannot be stored or returned.
- **Exclusive access**: a `mut` argument must not alias another argument passed
  by address. No two writers see the same data in one call.
- **Single owner for `[*]T`**: explicit `move`, explicit `vec.copy`; the compiler
  inserts release, with no GC and no borrow checker.
- **Checked purity**: `pure fn` cannot touch module variables, externs, or
  non-pure functions.
- **Deterministic `par`**: index-driven tabulation; the current implementation is
  serial, and results are specified to be order-independent.
- **Explicit host boundary**: host calls (`Host.*`) are the only source of time,
  randomness, and external I/O.
- **Self-hosted toolchain**: compiler, CLI, standard library, backends,
  formatter, emulator, and tests are Phyx. `lang/` must not contain JS/TS/npm
  code or references to an external implementation.

Phyx is pre-1.0. Read the reference files before inventing syntax; when this
skill and `lang/spec/` disagree, the specification and the compiler win.

## When to use

Use this skill whenever a task involves:

- writing, reviewing, refactoring, or debugging `.phx` programs;
- choosing types, memory ownership, error handling, modules, or pure functions;
- using `phx` commands, `phx.json`, targets, QEMU, the RV32 seed, or host calls;
- adding or changing the compiler, standard library, backends, tests, spec, or
  formal-verification obligations;
- evaluating whether a Phyx program is memory-safe, deterministic, and portable.

## Routing

Read only what the task needs:

| Task | Reference |
| --- | --- |
| Syntax, types, operators, statements, modules, tests | `references/language.md` |
| Value semantics, references, exclusive access, `move`, `vec.*`, stack/heap | `references/memory-and-ownership.md` |
| `Text`, `Result`, maps, `Json`, `Bytes`, `Blake2s`, `Sha256`, optional `Int64`/`Float64` | `references/standard-library.md` |
| `phx` commands, manifest, targets, seed, QEMU, installation | `references/toolchain-and-targets.md` |
| Changing the compiler or toolchain | `references/compiler-development.md` |
| Tests, negative tests, backends, self-host checks, formal obligations | `references/testing-and-verification.md` |
| Building systems or applications in Phyx | `references/applications-and-systems.md` |
| Error messages and fixes | `references/troubleshooting.md` |

Runnable examples live in `examples/`, `examples-std/`, and
`examples-optional/` under this skill directory. They are tested by
`skills/tests/check-skills.mjs`.

## Operating principles

1. **Inspect before editing.** Read `phx.json`, `phx.files` (if present), the
   relevant `.phx` files, and the tests that exercise the change. Match the
   existing code style and module boundaries.
2. **Do not guess language behavior.** Check `lang/spec/` and the references
   here. Compile and test; do not report success without running `phx check`,
   `phx fmt`, and the relevant tests.
3. **Keep the language self-hosted.** `lang/` contains only Phyx sources plus
   specification, documentation, formal obligations, manifests, and the seed.
   Do not add TypeScript, JavaScript, or npm packages under `lang/`.
4. **Do not edit generated or seed artifacts by hand.** Change Phyx sources,
   then rebuild native `phx` and the RV32 seed with the documented commands.
   The committed seed must match the sources byte-for-byte.
5. **Language changes ripple through the repository.** A language, standard
   library, or host-interface change needs: spec update, positive/negative tests,
   English and Chinese docs, changelog entry, and a formal obligation update.
6. **Keep behavior deterministic.** Do not add time, randomness, thread
   scheduling, or hidden global state outside the `Host` boundary. `par` results
   must not depend on evaluation order.
7. **Prefer the smallest safe mechanism.** A value that fits in `[N]T` should not
   become `[*]T`; a pure function should not become impure; a local operation
   should not widen a module boundary.

## Using Phyx for software

1. Read the project. A Phyx project is a directory of `.phx` files; the root may
   contain `phx.json` and `phx.files`. Standard library modules are copied into
   the project as `std/` (copy `lang/compiler/std/`). Optional `Int64.phx` and
   `Float64.phx` are copied from `lang/library/` to the project root.
2. Write or edit modules. File = module; use `use Alias = path/Module`;
   only `pub` items are visible. Tests are `test "name" { assert(...) }`.
3. Format and check:

   ```sh
   phx fmt <project>
   phx check <project>
   ```

4. Test on the self-hosted backends:

   ```sh
   phx test <project>
   phx test <project> --backend phyx
   phx test <project> --backend interp
   phx test <project> --backend rv32
   ```

5. Run and build:

   ```sh
   phx run <project> --entry Main.main
   phx build <project> -o app.wasm
   phx build <project> --target x86_64-macos --entry Main.main -o app
   ```

6. For performance questions use `phx prof`; for architecture questions read
   `references/applications-and-systems.md`. Do not assume `par` is parallel in
   this release.

A typical module skeleton:

```phyx
use Text = std/Text

struct Item { id: i32, count: i32 }

pub pure fn total(items: []Item) i32 {
  var sum = 0
  for item in items { sum += item.count }
  return sum
}

pub fn main() i32 {
  let items = [Item{id: 1, count: 2}, Item{id: 2, count: 3}]
  return total(items)
}

test "total sums counts" {
  let items = [Item{id: 1, count: 2}, Item{id: 2, count: 3}]
  assert(total(items) == 5)
}
```

## Changing the compiler

Read `references/compiler-development.md` in full before touching
`lang/compiler/`. The pipeline is:

```text
source → Lex → Parse → Expand → Check → Tir → Gen → Wasm → Encode → .wasm
```

High-level workflow:

1. Confirm the rule in `lang/spec/` (or add it) and find the closest existing
   implementation and tests.
2. Implement in the correct layer; keep dependencies one-way
   (`std → base → front end → wasm → gen → targets → observe/exec → tools/host →
   entry`). Check `lang/compiler/README.md` and `lang/compiler/NOTES.md`.
3. Add a positive test under `lang/tests/` and, for rejection rules, a case
   under `lang/tests-reject/` with `Main.phx` and `expect.txt`.
4. Update `lang/formal/obligations.md`; add or update the corresponding user
   docs in `lang/docs/en/` and `lang/docs/zh/`.
5. Format the changed Phyx files (`phx fmt`), run `scripts/test.sh`,
   `scripts/verify.sh`, and update `CHANGELOG.md`.

### Host-interface changes

Only `sys/Sys` extern functions form the host ABI. If their names or count
change, rebuild two generations of the seed (old seed → gen 1 → gen 2 → gen 3;
require gen 2 == gen 3; commit gen 2) and update the seed hash and size in
`lang/compiler/seed/README.md`. Do not manually patch `seed/phx.bin`.

## Verification gates

Run the narrowest sufficient gate first, then the full gate before reporting:

```sh
phx check lang/compiler
phx fmt --check lang/compiler
phx test lang/tests
phx test lang/tests --backend rv32
scripts/check-rejects.sh out/phx-<target>
scripts/check-quickstart.sh out/phx-<target>
scripts/test-backends.sh out/phx-<target>
scripts/check-selfhost.sh <target>
node scripts/check-docs.mjs
```

Use `PHX=/path/to/phx` or `PHX_BOOTSTRAP=/path/to/phx` only for local
development shortcuts; release/CI must build from the committed seed.

## Language pitfalls to avoid

- `if` and `match` are **statements**, not expressions. Use `var` plus returns or
  `match` arms with `return`/assignment. There is no `?:`.
- No tuples, no closures, no method syntax, no struct/string `==`, no implicit
  numeric conversion, no recursive types, no `free`, no exception values.
- `let`/`var` require initializers. `let` is immutable; `var` is mutable.
- `[]T` and `str` are views: parameters/arguments only, never fields, locals,
  return types, or array elements.
- `[*]T` is owned: cannot be copied by `let b = a`; use `vec.copy(a)` or
  `move a`. Use after move is rejected.
- `mut` parameters require `mut` at the call site and the exclusive-access rule
  at each call.
- A parameterized module starts with `module Name(params)` **without braces**;
  the rest of the file is its body; the file must be named `Name.phx`.
- `for c in string` yields `char`, not `i32`; convert with `i32(c)`.
- `^` is bitwise XOR, not exponentiation. Comparisons do not chain.
- Operator precedence is five levels, Go-shaped; `&` binds tighter than `==`.
- On target builds, `--entry` (or `phx.json` `entry`) is required.
- Native `phx` has no WebAssembly engine: `--backend engine` is unavailable;
  use `interp`, `phyx`, or `rv32`. `phx run` cannot provide host imports.

## When something fails

Read `references/troubleshooting.md` for exact diagnostic families and fixes.
The short rule: do not weaken the rule to silence the error; identify the
ownership/exclusivity/purity/calling-convention cause and fix the program.

## Final checklist

- [ ] Changed only the intended files; `lang/` remains Phyx-only.
- [ ] `phx fmt` applied to changed `.phx` files.
- [ ] `phx check` passes and relevant tests reflect the change.
- [ ] Positive and negative tests added/updated where appropriate.
- [ ] Spec, both languages of docs, formal obligations, and changelog updated
      for language-visible changes.
- [ ] Seed and self-host fixed point verified if the compiler/host interface
      changed.
- [ ] No external (non-self-hosted) implementation references were introduced.
