# Proofs (reserved)

This directory will contain proofs that connect the implementation and the
mechanized semantics to the obligations in `../obligations.md`.

Target theorems, in dependency order:

1. **Type and flow soundness** — well-typed programs do not get stuck on the
   compiler's static conditions (bounds, ownership, purity, exclusivity).
2. **Memory safety** — every step preserves the validity of addresses, object
   lengths, and ownership metadata; no dangling reference, use-after-move, or
   out-of-bounds access.
3. **Exclusive access** — the static check implies the runtime absence of two
   live mutable paths to the same location during a call.
4. **Determinism** — programs without host imports evaluate to a unique result,
   independent of evaluation order for `par`.
5. **Translation soundness** — generated Wasm (and the native backends) refine
   the verified semantics; any unverified backend remains in the trusted base.

Each proof will state its assumptions (including the trusted computing base)
and the exact specification clause it establishes. No proof is claimed before
the artifact is checked and linked in `../obligations.md`.
