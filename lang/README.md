# Phyx language

Everything in this directory is part of the Phyx language: the self-hosted
toolchain in `compiler/`, the standard library that ships with it, the
Phyx-native test suite, the specification, and the documentation.

```text
lang/
  compiler/     the self-hosted compiler and phx command, plus the seed and std/
  tests/        Phyx test projects (positive tests)
  tests-reject/ negative compile test projects (one directory per case)
  library/      optional root libraries: Int64.phx, Float64.phx
  spec/         normative specification and conformance map
  formal/       verification obligations and reserved proof directories
  docs/         user and contributor documentation, English and Chinese
```

Rules:

- `lang/` contains **only Phyx sources** plus the specification, documentation,
  formal verification obligations, `phx.json`/`phx.files` manifests, and the
  bootstrap seed.
- The compiler in `compiler/` is the only implementation in this repository.
- Test projects use Phyx's own `test` blocks and run with `phx test`.
- Verification obligations live in `formal/obligations.md`; each obligation
  links a specification clause to executable evidence and a planned proof.

## Building the toolchain

```sh
scripts/build-phx.sh <target>        # from the repository root
```

See `compiler/README.md` for the toolchain layout and `spec/` for the language
itself.

## Standard library

The modules in `compiler/std/` are the standard library used by the toolchain:
`Text`, `Result`, `IntMap`, `StrMap`, `Json`, `Bytes`, `Blake2s`, `Sha256`.
They are sourced into a project directory (currently by copying `std/` into the
project) and imported with `use Text = std/Text`. There is no package manager
or automatic standard-library search path yet.

`Float64` and `Int64` are additional library modules for 64-bit floating-point
and integer operations; a project copies the `.phx` file in when it needs them,
since those operations are expressed as Phyx library functions rather than
compiler builtins.

A separately installable standard-library package format is future work.
