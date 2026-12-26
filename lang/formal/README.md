# Formal verification

Phyx is pre-1.0 and has not been mechanically verified. This directory is the
reserved home for the verification effort: the obligations that should
eventually be proved, the mechanized semantics they refer to, and the
translation-validation work for the backends. It contains documents and
specification obligations only; no proof is claimed until a proof artifact is
linked from `obligations.md`.

## Why this exists

The compiler and runtime are the trusted computing base of the language. The
memory-safety, determinism, and exclusivity guarantees in `lang/spec/` currently
rest on the self-hosted implementation and the Phyx test suite. To raise the
reliability of the language we need three complementary mechanisms:

1. **Executable conformance tests** — `lang/tests`, including positive tests
   and negative compile tests (`lang/tests-reject`), run on every backend.
2. **Differential and generative testing** — comparison of the reference
   interpreter, the Wasm interpreter, and native translations, plus future
   property/fuzz campaigns.
3. **Machine-checked proofs** — mechanized semantics, soundness of the type
   checker and flow analysis, and translation validation for the backends.

This directory defines the third mechanism and records how it connects to the
other two.

## Directory layout

```text
lang/formal/
  README.md          this file: scope, workflow, and trust boundary
  obligations.md     catalogue of invariants, current evidence, proof status
  semantics/         mechanized operational semantics (future)
  proofs/            type-system, memory-model, purity, and ownership proofs
                     (future)
  translation/       translation-validation obligations and per-backend plans
                     (future)
```

The subdirectories are placeholders. They are intentionally under `lang/`, so
formal artifacts can be checked alongside the specification and tests. The
language implementation under `lang/compiler/` remains 100% Phyx; proof
assistants and test harnesses live outside the compiler and are never required
to build or run `phx`.

## Workflow and gates

- Every new normative rule in `lang/spec/` gains an obligation in
  `obligations.md` and at least one executable test in `lang/tests`.
- A proof artifact must state its assumptions, the specification clause it
  proves, and the compiler revision it was checked against.
- Once a proof checker is part of CI, its result becomes a required gate next
  to the fixed-point check; until then the status column is explicitly
  `PLANNED`.
- Formal statements and tests must agree. If a proof disagrees with a test, the
  mismatch is a bug in one of them, not a reason to weaken the test.

## Trusted computing base

Even after verification, the following remain trusted: the host OS, QEMU when
used, the seed binary's initial provenance, the proof assistant and its kernel,
and any unverified part of the parser or runtime. The verification plan aims to
shrink this list, not to hide it.

## Getting started

Read [`obligations.md`](obligations.md) for the catalogue and
`lang/spec/README.md` for the normative rules. The current executable evidence
is listed in `lang/spec/conformance.md`.
