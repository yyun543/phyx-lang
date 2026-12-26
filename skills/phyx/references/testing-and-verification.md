# Testing and verification

Docs: `lang/docs/en/verification.md`; obligations:
`lang/formal/obligations.md`; conformance map:
`lang/spec/conformance.md`.

## Test types and locations

| Type | Location | How it runs |
| --- | --- | --- |
| Positive language tests | `lang/tests/*.phx` | `phx test lang/tests` |
| Standard-library tests | `lang/tests/stdlib.phx` (std copy in `lang/tests/std/`) | `phx test lang/tests` |
| Negative compile tests | `lang/tests-reject/<case>/Main.phx` + `expect.txt` | `scripts/check-rejects.sh <phx>` |
| Examples | `lang/examples/*/` | `phx test lang/examples/<dir>` |
| Skill examples | `skills/phyx/examples/` | `skills/tests/check-skills.mjs` |
| Skill std example | `skills/phyx/examples-std/` | same script (copies std to a temp project) |
| Skill optional example | `skills/phyx/examples-optional/` | same script (copies `Int64.phx`/`Float64.phx`) |
| Self-host fixed point | seed + `scripts/check-selfhost.sh` | stage 2 == stage 3 |
| Seed consistency | `scripts/test.sh` | fresh seed build equals committed seed |
| Quickstart | `scripts/check-quickstart.sh` | documented commands work with `.` |
| Docs/skill checks | `node scripts/check-docs.mjs`, `node skills/tests/check-skills.mjs` | structure/link/content checks |
| Formal obligations | `lang/formal/obligations.md` | tracked; no machine proofs claimed in 0.1.0 |

## Backend matrix

Every self-hosted backend runs the same suite:

```sh
phx test lang/tests --backend phyx    # reference interpreter
phx test lang/tests --backend interp  # Wasm interpreter
phx test lang/tests --backend rv32    # Wasm→RV32 + emulator
scripts/test-backends.sh out/phx-<target>
```

The native `phx` has no WebAssembly engine (`--backend engine` unavailable).
`phx test`/`run` default to `interp`. Test blocks compile only in test mode.

## Writing a positive test

```phyx
test "descriptive name" {
  assert(expr == expected)
  assert(expr2, "explain the failure")
}
```

- Each test starts with clean memory; deterministic tests must not depend on
  ambient time/randomness. Do not assume `par` is currently fast/parallel.
- Prefer small, explicit expected values; test both normal and boundary cases.
- If a test uses `std`, ensure `std` is copied into the project (`lang/tests/std`
  is kept in sync by `scripts/sync-std.sh`).

## Writing a negative compile test

Create `lang/tests-reject/<case>/Main.phx` containing invalid code and
`expect.txt` containing a stable diagnostic fragment, for example:

```text
was moved
```

`scripts/check-rejects.sh` requires `phx check` to exit non-zero and stderr to
contain that fragment. Current cases cover:

- `move_use_after_move` — use after `move` (`was moved`);
- `mut_alias` — exclusive access violation (`exclusive access`);
- `impure_function` — module variable in `pure fn` (`cannot use module variable`);
- `non_exhaustive_match` — missing enum arm (`match is not exhaustive`);
- `implicit_vector_copy` — `let b = a` on `[*]T` (`not copied implicitly`);
- `oversized_frame` — frame larger than stack (`whole stack is`);
- `type_mismatch` — `return "x"` from `i32` (`expected i32, found str`).

When changing diagnostics, keep expected fragments stable enough to test intent
without freezing incidental wording.

## Canonical verification commands

```sh
phx check lang/compiler
phx fmt --check lang/compiler
phx test lang/tests
scripts/check-rejects.sh out/phx-<target>
scripts/test-backends.sh out/phx-<target>
scripts/check-quickstart.sh out/phx-<target>
scripts/check-selfhost.sh <host-target>
node scripts/check-docs.mjs
node skills/tests/check-skills.mjs out/phx-<target>
```

With QEMU unavailable locally, `PHX_BOOTSTRAP=out/phx-<target>` can supply a
self-hosted `phx` as stage 1 for `check-selfhost.sh`; CI/releases must use the
committed seed instead.

## Formal verification obligations

`lang/formal/obligations.md` lists `INV-01` … `INV-12` with spec references,
implementation areas, current executable evidence, planned proof method, and
status (`TESTED`/`PLANNED`/`PROVEN`). No obligation is `PROVEN` in 0.1.0.

- `lang/formal/semantics/` reserves mechanized operational semantics.
- `lang/formal/proofs/` reserves type/flow soundness, memory safety, exclusive
  access, determinism, and translation proofs.
- `lang/formal/translation/` reserves translation validation for Wasm and native
  backends.

When adding a normative rule: update spec, add positive/negative tests, add an
obligation row, and update both docs languages. Do not mark an obligation
`PROVEN` without a machine-checked artifact and its assumptions/revision.

## Trust boundary

The compiler and runtime are the trusted computing base. Host OS, QEMU, proof
assistant kernels, and the seed's bootstrap role also remain trusted. Formal
verification is planned, not claimed; executable tests are the current baseline.

## CI

`.github/workflows/ci.yml` runs on Linux and macOS:

1. install QEMU;
2. `scripts/verify.sh` (seed bootstrap, fixed point, language tests, rejects,
   backends, quickstart);
3. `node scripts/check-docs.mjs`.

`.github/workflows/release.yml` builds release artifacts from the seed on `v*`
tags. The VS Code extension job runs grammar tests.
