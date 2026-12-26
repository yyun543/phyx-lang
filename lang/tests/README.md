# Phyx conformance tests

This directory is a Phyx project. Run it with:

```sh
phx test lang/tests
phx test lang/tests --backend phyx
phx test lang/tests --backend interp
phx test lang/tests --backend rv32
```

## Layout

| Path | Purpose |
| --- | --- |
| `basics.phx` | Operators, control flow, structs, enums, `match`, modules, wrapping arithmetic |
| `memory.phx` | Value copies, slices, dynamic arrays, ownership and `move` |
| `concurrency.phx` | `par` tabulation and order independence |
| `generics.phx`, `Cell.phx` | Parameterized modules |
| `numbers.phx` | Conversions, `f32`, bit patterns, strings and chars |
| `stdlib.phx` | `Text`, `Result`, maps, `Json`, `Bytes`, `Blake2s`, `Sha256` |
| `../tests-reject/` | Negative compile tests; each directory has `Main.phx` and `expect.txt` |
| `std/` | Copy of `lang/compiler/std/`, kept in sync by `scripts/sync-std.sh` |

## Conventions

- Tests are top-level `test "name" { ... }` blocks with `assert(...)`; they are
  compiled and run only in test mode.
- A positive test must be deterministic and must not call `par` expecting a
  parallel speed-up (the current backend is serial).
- A negative test is a directory under `../tests-reject/`. `scripts/check-rejects.sh`
  requires `phx check` to exit non-zero and the output to contain the fragment
  in `expect.txt`.
- Every normative rule in `lang/spec/` should have at least one positive or
  negative test; update `lang/spec/conformance.md` when adding one.
- Tests run on the `phyx`, `interp`, and `rv32` backends through
  `scripts/test-backends.sh`.

## Planned mechanisms

The `lang/formal/` directory records the proof obligations that correspond to
these tests. Future work reserved here: property-based generators for the type
checker, a deterministic mutation corpus for parser and diagnostics, and a
fuzz harness for Wasm decoding and the native translators. New tests should
remain Phyx programs so they can run without external tooling.
