# Diagnostics and troubleshooting

Use the diagnostic's file/line, the concrete message, and the rule it cites. Do
not silence a rule by weakening tests. `phx check --json` gives structured
objects; `phx fmt` fixes whitespace/indentation only.

## Ownership and exclusive access

| Diagnostic fragment | Cause | Fix |
| --- | --- | --- |
| `a was moved (move a); assign it again before using it` | Using a local after `let b = move a` | Use `b`; reassign `a` (e.g. `a = vec.copy(...)` / `move ...`) before later use; or avoid moving |
| `... owns a [*]T and is not copied implicitly` | `let b = a` on a `[*]T` | `let b = vec.copy(a)` for a deep copy, or `let b = move a` to transfer ownership |
| `... exclusive access` / two arguments cannot both use path | Two `mut` arguments overlap (same variable/part or unknown indices) | Pass disjoint paths (`p.x`/`p.y`, `a[0]`/`a[1]`), copy a scalar, or restructure the call to one mutable path |
| `... cannot use module variable ...` | `pure fn` reads/writes module `var` | Pass the value as a parameter/return, or mark the function non-pure and keep the impurity at the boundary |
| `match is not exhaustive: ...` | Missing enum variants / pattern coverage | Add missing arms or `_ =>`; cover all variants |
| `its locals need ... bytes of stack but the whole stack is ...` | Frame larger than stack region | Shrink arrays, allocate `[*]T` on the heap, or raise `stackBytes` in `phx.json` |
| `expected ... found ...` | Type mismatch (e.g. returning `str` from `i32`) | Convert explicitly or change the signature; there are no implicit numeric conversions |
| `unknown name ... (did you mean ...?)` | Typo / missing `use`/declaration | Fix spelling or declare/import |
| `... needs the Int64 library: add Int64.phx ...` | Project uses `i64`/`u64`/`f64` without library at project root | Copy `lang/library/Int64.phx` and/or `Float64.phx` to the project root; keep exact filenames |

## Syntax and language shape

- `module Name(params)` is not a braced item; it is the first item of
  `Name.phx` and the rest of the file is its body. Don't write `module X(...) {`.
- `if`/`match` are statements, not values. Use `var` plus `if`/`match` with
  `return`/assignment; no `?:`, no tuple returns, no closures.
- Array type is `[N]T`, not `[T; N]` or `T[N]`.
- `let`/`var` need an initializer; use `var` if the value changes.
- `use` syntax is `use Alias = path/Module` (template args:
  `use Ints = Stack(i32, 16)`).
- Statements are separated by newlines; a line beginning with a binary operator
  does not continue the previous line. Put the operator at the end of the line.
- `^` is XOR, not exponentiation. `1 < x < 3` is rejected; use `1 < x && x < 3`.
- String iteration yields `char`; convert with `i32(c)` when arithmetic is needed.

## Views and dynamic arrays

- `[]T` and `str` cannot be stored in variables/fields, returned, or put in
  arrays; only parameters and arguments. Copy to `[N]T`/`[*]T` to keep data.
- A `[*]T` cannot be a module variable or constant; keep it local and pass with
  `mut`.
- If a slice/index refers to a buffer that was pushed/grown, restructure: take
  the slice after the growth or operate through indices.
- `vec.pop` on empty traps; check `len(v) > 0` first if emptiness is expected.

## Toolchain and runtime

- `phx: no .phx files under .` — ensure the directory contains `.phx` files and
  you are in the right directory; `phx` must be recent (this was fixed in 0.1.0).
  Use `phx check <dir>` explicitly if unsure.
- `no entry function` / `write --entry ...` — native target builds need an entry
  (`--entry Main.main`) or `"entry"` in `phx.json`; Wasm builds without target
  don't require an entry.
- `the program calls host functions (extern fn), which phx run cannot provide`
  — `phx run`/`phx test` have no host adapter. Run pure code, or supply a host
  implementation/use a host-enabled environment; `Host` functions are imports.
- `--backend engine` unavailable — native `phx` has no host Wasm engine. Use
  `phyx`/`interp`/`rv32`; in browser, use the playground's Wasm compiler runner.
- `no phx.files, and this host cannot list directories` — QEMU semihosting cannot
  list directories. Run `phx files <project>` on a host that can list them, or
  write `phx.files` (one `.phx` path per line).
- `phx.files lists X, which cannot be read` — regenerate the list with
  `phx files`; ensure paths are relative and use `/`.
- Heap exhaustion `unreachable` / exit 129 — raise `maxPages` or reduce live
  `[*]T` data; guest RAM is fixed at build (`--ram`); `phx build` for `phx`
  itself needs `--ram 160` (min 128).
- Recursion stack trap — default stack 64 KiB; raise `stackBytes` or convert
  recursive input handling to an explicit stack/array (as `Json` does).
- Seed/self-host failures — rebuild correctly: old seed → gen 1 → gen 2 → gen 3,
  require gen 2 == gen 3; verify `scripts/check-selfhost.sh`; check seed hash/size
  in `lang/compiler/seed/README.md`; never edit seed bytes by hand.
- QEMU missing — install `qemu-system-riscv32`; `scripts/build-phx.sh` needs it.
  Prebuilt native `phx` needs no QEMU to use; only bootstrap from source does.

## Working with the repository

- `lang/` must stay Phyx-only; `scripts/check-docs.mjs` rejects JS/TS and
  external-implementation references under `lang/`.
- `phx fmt` is idempotent and does not alter line breaks; run it after `.phx`
  edits.
- Test changes on `phyx`, `interp`, and `rv32` (`scripts/test-backends.sh`).
- For language-visible changes update `lang/spec/`, `lang/tests/`,
  `lang/tests-reject/` as needed, `lang/docs/en/` and `lang/docs/zh/`, and
  `lang/formal/obligations.md`.
- `lang/tests/std` is a copy: run `scripts/sync-std.sh` after changing
  `lang/compiler/std`.
- Check `lang/compiler/NOTES.md` for known limits (no incremental compilation,
  serial `par`, no engine backend, etc.).
