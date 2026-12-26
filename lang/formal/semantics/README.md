# Mechanized semantics (reserved)

This directory will hold a machine-checked formalization of the Phyx
operational semantics and its relationship to the normative prose in
`lang/spec/`.

Planned contents:

- a core-value and store model matching `spec/memory.md`;
- small-step rules for expressions, statements, calls, traps, and `match`;
- evaluation of `pure fn` and `par` with an order-independent result;
- the host boundary as the only source of non-determinism;
- the relation between the source semantics and the subset of Wasm emitted by
  `gen/`.

The proof assistant is not fixed yet. Lean 4 is the leading candidate because the
language is small and dependent types fit the tree/pool data structures used by
the compiler; the final choice will be recorded here before the first artifact
is committed.

No mechanized semantics is present in 0.1.0. Until one exists, `lang/spec/` is
normative and the executable evidence is `lang/tests/` plus the tables in
`../obligations.md`.
