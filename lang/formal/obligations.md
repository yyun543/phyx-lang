# Verification obligations

This catalogue is the bridge between the normative specification, the
implementation, the automated tests, and future proofs. Status values:

- **TESTED** — exercised by executable Phyx tests or negative tests; not a
  proof.
- **PLANNED** — no proof artifact yet; the planned method is recorded so the
  obligation can be picked up without redesigning the directory.
- **PROVEN** — a machine-checked proof artifact exists and is linked here.
  No obligation is PROVEN in 0.1.0.

| ID | Property | Spec | Implementation area | Current executable evidence | Planned formal method | Status |
| --- | --- | --- | --- | --- | --- | --- |
| INV-01 | Value semantics: assignment and non-`mut` passing copy aggregates | `spec/memory.md`, `spec/semantics.md` | `sema`, `gen`, `wasm/rv32` lowering | `lang/tests/memory.phx` (`arrays copy on assignment`, `slice views and bounds`) | mechanized operational semantics; simulation theorem | TESTED |
| INV-02 | References are confined to one call: no stored slices or `mut` references, no dangling references | `spec/memory.md` | parser/checker grammar for views and `mut` parameters | reject cases (`mut_alias`); `lang/tests/memory.phx` | progress-and-preservation for the view fragment | PLANNED |
| INV-03 | Exclusive access: a `mut` argument cannot alias another argument passed by address | `spec/memory.md` | `sema` exclusivity checks, call-graph check for module variables | reject case `mut_alias`; `lang/tests/memory.phx` | mechanized proof of the alias/overlap relation and checker soundness | PLANNED |
| INV-04 | Purity: `pure fn` does not read/write module variables or call `extern`/non-pure functions | `spec/semantics.md` | `sema` purity check | reject case `impure_function`; `lang/tests/concurrency.phx` | proof that the purity analysis is sound with respect to the operational semantics | PLANNED |
| INV-05 | Ownership of `[*]T`: single owner, explicit `move`, compiler-inserted release, no use after move | `spec/memory.md` | `sema` move/ownership flow, `gen` release insertion, heap runtime | reject cases `implicit_vector_copy`, `move_use_after_move`; `lang/tests/memory.phx` | linear-logic/ separation-logic model of buffers and a refinement proof for the runtime | PLANNED |
| INV-06 | Bounds and resource safety: indices checked; stack overflow and heap exhaustion trap; oversized frames rejected | `spec/memory.md`, `spec/abi.md` | `sema` constant checks, `gen` bounds/stack probes, `heap` | `lang/tests-reject/oversized_frame`; `lang/tests/memory.phx` | memory-safety theorem for the generated Wasm plus explicit stack/heap bounds lemma | PLANNED |
| INV-07 | Determinism: pure expressions, deterministic `par`, no ambient time or randomness | `spec/semantics.md` | language design + host boundary (`Host`) | `lang/tests/concurrency.phx`; host-call boundary tests | observational determinism proof; `par` confluence lemma | PLANNED |
| INV-08 | Trap kinds and behaviour are consistent across the reference interpreter and compiled backends | `spec/abi.md` | `wasm/` interpreter, `backend/`, `a64/`, `rv64/`, `x64/` | `scripts/test-backends.sh` runs the suite on `phyx`, `interp`, `rv32` | refinement relation per backend; translation validation as a stepping stone | PLANNED |
| INV-09 | Wasm binary encoding/decoding and validation preserve the module semantics | `spec/abi.md` | `wasm/Encode`, `Decode`, `Validate` | none yet in-repo | verified encoder/decoder and validator, or translation validation against an independent validator | PLANNED |
| INV-10 | Native translations preserve the observable semantics of the validated Wasm module | `spec/abi.md`, `spec/toolchain.md` | `backend/`, `a64/`, `rv64/`, `x64/` | fixed-point self-hosting; per-backend test suite | per-backend simulation relation; translation validation at compile time | PLANNED |
| INV-11 | Bootstrap fixed point and seed reproducibility | `spec/toolchain.md`; `compiler/seed/README.md` | seed, `cli/`, self-host build | `scripts/check-selfhost.sh`; `scripts/test.sh` checks the seed against the sources | reproducible builds / artifact hash check (not a semantic proof) | TESTED |
| INV-12 | The type checker rejects ill-typed programs before code generation | `spec/grammar.md`, `spec/types.md` | `sema` | positive test suite; negative tests in `lang/tests-reject` | soundness and completeness of the type and flow analyses | PLANNED |

## Adding an obligation

1. Add the normative rule to `lang/spec/` (or point to the existing clause).
2. Add at least one executable test under `lang/tests/`; for rejection rules,
   add a directory under `lang/tests-reject/` with `Main.phx` and `expect.txt`.
3. Add a row here with the spec link, implementation area, evidence, planned
   method, and status.
4. When a proof is checked, add the artifact under `proofs/`, `semantics/`, or
   `translation/`, record the assumptions and compiler revision, and change the
   status to PROVEN.
