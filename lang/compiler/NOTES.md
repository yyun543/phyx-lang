# Compiler notes

This compiler is the only implementation of Phyx in this repository. The
toolchain is layered; see `README.md` for the directory map and `lang/spec/`
for the language.

## Current limits

- No incremental compilation; every request parses the whole project.
- No parallel backend for `par`; it is evaluated serially.
- The native `phx` does not embed a WebAssembly engine, so `--backend engine`
  is not available. `interp`, `phyx`, and `rv32` are.
- The reference interpreter recurses on the host stack (about 600 levels);
  compiled backends get more depth from their fixed stack.
- Debug locations are side tables. They do not change the bytes of the Wasm
  module or of native images.
- The seed may lag behind the sources. `scripts/check-selfhost.sh` verifies the
  fixed point from stage 2 onward; `scripts/test.sh` checks that the committed
  seed matches a fresh build of the sources.

## Changing the host interface

If the `extern fn` names or count in `sys/Sys` change, rebuild two generations
of the seed: old seed → generation 1 → generation 2 → generation 3, require
generation 2 == generation 3, and commit generation 2. See
`seed/README.md`.

