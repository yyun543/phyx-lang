# Conformance map

The conformance suite is `lang/tests`, written in Phyx and run with
`phx test lang/tests`. This table maps normative areas to the files and test
blocks that exercise them.

| Specification | Test file | Blocks |
| --- | --- | --- |
| [lexical.md](lexical.md) — literals, strings, chars | `numbers.phx` | `char values and strings` |
| [grammar.md](grammar.md) — operators and precedence | `basics.phx` | `integer operators and precedence` |
| [grammar.md](grammar.md) — control flow | `basics.phx` | `control flow`, `match patterns` |
| [grammar.md](grammar.md) — declarations | `basics.phx` | `struct and enum values` |
| [types.md](types.md) — scalar conversions, wrap | `basics.phx`, `numbers.phx` | `arithmetic wrap`, `integer conversions` |
| [types.md](types.md) — f32 rounding and bit access | `numbers.phx` | `f32 conversion ...`, `f32 bit patterns`, `f32 arithmetic` |
| [types.md](types.md) — arrays, slices, copy | `memory.phx` | `arrays copy on assignment`, `slice views and bounds` |
| [types.md](types.md) — `[*]T`, ownership | `memory.phx` | `dynamic arrays grow and pop`, `dynamic array move into a struct`, `vec.copy is an explicit deep copy`, `arrays of structs and nested dynamic arrays` |
| [semantics.md](semantics.md) — purity, tabulation | `concurrency.phx` | all blocks |
| [semantics.md](semantics.md) — Result and `try` | `stdlib.phx` | `Result and try` |
| [semantics.md](semantics.md) — tests and assertions | every file | every `test` block |
| [modules.md](modules.md) — imports, visibility | `basics.phx` | `modules and pure functions` |
| [modules.md](modules.md) — parameterized modules | `generics.phx` | all blocks |
| [modules.md](modules.md) — standard library | `stdlib.phx` | Text, map, Json, Bytes, hash blocks |

Additional checks performed by scripts:

- `phx check lang/compiler` — the compiler type-checks itself.
- `phx fmt --check lang/compiler` — the compiler is in canonical format.
- `check-selfhost.sh` — the seed builds a native `phx`; stage 2 and stage 3 are
  byte-identical.
- `phx test lang/tests --backend rv32` — the suite also passes on the RV32
  backend.

## Negative compile tests

`scripts/check-rejects.sh` runs every directory under `lang/tests-reject/`.
Each directory contains `Main.phx` (which must be rejected) and `expect.txt`
(a diagnostic fragment that must appear):

| Case | Rule | Expected fragment |
| --- | --- | --- |
| `move_use_after_move` | Use of a moved `[*]T` | `was moved` |
| `mut_alias` | Exclusive access | `exclusive access` |
| `impure_function` | Purity | `cannot use module variable` |
| `non_exhaustive_match` | Exhaustive `match` | `match is not exhaustive` |
| `implicit_vector_copy` | Single owner of `[*]T` | `not copied implicitly` |
| `oversized_frame` | Stack bound | `whole stack is` |
| `type_mismatch` | Type checking | `expected i32, found str` |

## Backend matrix

`scripts/test-backends.sh` runs the positive suite on `phyx`, `interp`, and
`rv32`. `scripts/check-selfhost.sh` verifies the self-hosting fixed point, and
`scripts/check-quickstart.sh` replays the documented getting-started commands.

## Formal verification

The obligation catalogue, planned methods, and current status are in
[`../formal/obligations.md`](../formal/obligations.md). No obligation is claimed
as proven in 0.1.0; the executable evidence above is the current baseline.
