# Verification and testing

Phyx is pre-1.0. Reliability comes from several independent layers, each with a
directory and a gate in the repository.

## Layers of evidence

| Layer | Location | What it establishes |
| --- | --- | --- |
| Normative specification | `lang/spec/` | The rules a conforming implementation must follow |
| Positive tests | `lang/tests/*.phx` | Executable programs that must compile and pass |
| Negative tests | `lang/tests-reject/` | Invalid programs that must be rejected with a specific diagnostic |
| Backend matrix | `scripts/test-backends.sh` | The same tests pass on `phyx`, `interp`, and `rv32` |
| Self-hosting fixed point | `scripts/check-selfhost.sh` | Stage 2 and stage 3 compilers are byte-identical |
| Seed consistency | `scripts/test.sh` | The committed RV32 seed is rebuilt byte-for-byte from the sources |
| Getting-started smoke test | `scripts/check-quickstart.sh` | The documented install-and-run commands actually work |
| Formal obligations | `lang/formal/` | The catalogue of properties planned for machine-checked proof |

No machine-checked proof is claimed in 0.1.0. The obligation catalogue is the
contract for incremental verification.

## Running the checks

With a native `phx` on your `PATH` (or at `out/phx-<target>`):

```sh
phx check lang/compiler
phx fmt --check lang/compiler
phx test lang/tests
phx test lang/tests --backend phyx
phx test lang/tests --backend interp
phx test lang/tests --backend rv32
scripts/check-rejects.sh out/phx-<target>
scripts/check-quickstart.sh out/phx-<target>
scripts/check-selfhost.sh <target>
```

The negative tests are directories with a `Main.phx` that must fail to compile
and an `expect.txt` containing a diagnostic fragment. They cover moved dynamic
arrays, overlapping `mut` arguments, impure functions, non-exhaustive matches,
implicit copies of `[*]T`, oversized stack frames, and type mismatches.

## Formal verification

`lang/formal/` reserves the structure for future machine-checked work:

- `obligations.md` — invariants, specification references, current evidence,
  planned proof method, and status (`TESTED`, `PLANNED`, `PROVEN`);
- `semantics/` — mechanized operational semantics (reserved);
- `proofs/` — type/flow soundness, memory safety, exclusive access, determinism,
  and translation soundness (reserved);
- `translation/` — translation validation for Wasm and native backends (reserved).

The compiler stays 100% Phyx. Proof assistants and test harnesses are
development tooling and are not required to build or run `phx`.

## Trust boundary

Even with proofs, the host OS, QEMU, the proof assistant's kernel, and the
initial provenance of the seed remain trusted. The goal is to make the boundary
explicit and shrink it over time, not to hide it.

## Adding a rule

1. State the rule in `lang/spec/`.
2. Add at least one executable test in `lang/tests/` — a `test "..."` block, or
   a `lang/tests-reject/<name>/` directory with `Main.phx` and `expect.txt`.
3. Add or update an obligation in `lang/formal/obligations.md`.
4. If the rule is user-visible, update both `lang/docs/en/` and
   `lang/docs/zh/`.
