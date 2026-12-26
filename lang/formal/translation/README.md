# Translation validation (reserved)

This directory covers preserving semantics from Phyx to Wasm and from Wasm to
the native targets (`rv32`, `a64`, `rv64`, `x64`).

Planned approach:

- define a validation relation between a validated Wasm module and the
  machine-code/instruction sequence emitted for each backend;
- validate per function, leaving the trusted base as small as practical;
- reuse the existing interpreters and the executable conformance suite as
  oracles while the validator is developed;
- treat the Wasm encoder/decoder/validator as their own refinement obligation
  (see INV-09 in `../obligations.md`).

Current evidence is executable rather than a proof:
`scripts/check-selfhost.sh` (bootstrap fixed point), `scripts/test-backends.sh`
(all available backends), and `scripts/check-rejects.sh` (negative compile
tests).
