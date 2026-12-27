# FAQ and status

This page collects the design questions that come up most often. For the
system map, start at [Architecture diagrams](architecture.md); for current
limitations see [Verification and testing](verification.md).

## Language and design

**What does the name mean?** PHYX is a recursive acronym: *PHYX Harmonizes You &
X*. *You* is the human programmer; *X* stands for the unknown, a complex
system, or an AI agent. The name states the design goal: human intuition and
AI-generated code align under one deterministic grammar, with minimal cognitive
load.

**Is Phyx production-ready?** No. It is pre-1.0. The language is used to build
its own toolchain and its tests pass, but there is no formal standardization, no
independent audit, and no stability guarantee across minor releases.

**Why no garbage collector?** Values are copied, references live only within a
single call, and dynamic arrays have a single owner. No object needs tracing.
The trade-off is explicit `vec.copy` and `move`.

**Why no borrow checker?** References cannot be stored, so they cannot outlive
their referent. The only rule is exclusive access at a call site. No lifetime
annotations are required.

**Does Phyx support threads?** `par` produces an array from a pure expression of
the index. Data races cannot be written. In 0.1.0 it is evaluated serially; a
parallel backend is future work.

## Platforms and tooling

**Does it target browsers?** The compiler and generated modules compile to Wasm,
and the website playground runs the compiler in a Web Worker using the browser's
Wasm engine. There is no wasm32-wasi CLI target; the built-in `interp` and
`rv32` backends are always available in the native `phx`.

**Which platforms can I build for?** macOS and Linux on x86-64 and arm64, plus
bare-metal RV32, AArch64, RV64, and x86-64 images. Windows is not a native
target in 0.1.0. macOS release binaries are ad-hoc signed and may require a
local approval step when downloaded. See
[Targets and self-hosting](targets.md).

**Is there a package manager?** No. Dependencies are directories in the project
with vendored sources; `phx.json` can pin their hashes. The standard library is
copied into a project when used. See
[Modules and standard library](modules-and-stdlib.md).

**What do I need to run Phyx?** A released `phx` binary, or QEMU and the
committed RV32 seed to build one from source. The bootstrap and release flow is
in [Targets and self-hosting](targets.md) and [Figure 13](architecture.md).

## Contributing

**How can I help?** Read `CONTRIBUTING.md`, run the tests, and send issues or
pull requests. The code of conduct applies to all project spaces.

## Read next

- [Architecture diagrams](architecture.md) — the visual map.
- [Verification and testing](verification.md) — tests, gates, and assurance.
- [Agent skills](skills.md) — guidance for AI coding agents.
