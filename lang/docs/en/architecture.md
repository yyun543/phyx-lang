# Architecture diagrams

This page is the visual map of Phyx. The 14 diagrams move from the system
boundary to the compiler, memory model, runtime, native backends, toolchain,
verification system, and Agent Skill. Each diagram has an English and a Chinese
version; the editable sources and exports live under `lang/docs/diagrams/`.

Start with **Figure 01** for the system view. If you are working on the
compiler, read **Figures 02–04** next; for runtime and targets, continue with
**Figures 05–09**. The last group covers execution, tooling, the standard
library, delivery, and assurance.

The diagrams are a companion to the explanation, not a replacement for the
normative rules in `lang/spec/`. Captions link to the page that explains the
design in more depth.

| Group | Figures | Question answered |
| --- | --- | --- |
| System and compiler | 01–04 | What are the major components, and how does source become a checked module? |
| Memory and runtime | 05–07 | What are the ownership and access rules, and how do IR, memory, Wasm, and the heap fit together? |
| Native targets and images | 08–09 | How does the shared backend produce RV32, AArch64, RV64, and x86-64 images? |
| Execution, tooling, and delivery | 10–13 | How are locations reconstructed, how does the driver use the host, what ships in the standard library, and how is the toolchain bootstrapped? |
| Verification and Agent Skill | 14 | Which evidence supports each invariant, and how does the Agent Skill fit in? |

## 1. System and compiler

### Figure 01 — Phyx language architecture: semantics, compilation, and assurance

![C4 container diagram of the Phyx language, compiler, standard library, runtime, and assurance system](../assets/diagrams/01-phyx-language-architecture-semantics-compilation-assurance.en.svg)

*Figure 01. C4 Container view: the developer and AI agent use the CLI, the
self-hosted compiler, the standard library, and the runtime/targets; the
specification and assurance container supports all of them. See
[Getting started](getting-started.md) and [Compiler internals](compiler-internals.md).*

### Figure 02 — Compiler dataflow and layered dependencies

![Artifact dataflow and UML package diagram of the Phyx compiler](../assets/diagrams/02-phyx-compiler-dataflow-and-layered-dependencies.en.svg)

*Figure 02. Artifact dataflow (`Lex → Parse → Expand → Check → Gen → Encode`)
and the package layers that enforce the compiler's dependency direction. See
[Compiler internals](compiler-internals.md).*

### Figure 03 — Frontend: syntax and module expansion

![AST object graph and artifact dataflow of the Phyx frontend](../assets/diagrams/03-frontend-syntax-and-module-expansion.en.svg)

*Figure 03. The frontend turns source into tokens, a parsed module, and an
expanded module; the AST is represented as an object graph with interned
symbols and side tables. See [Compiler internals](compiler-internals.md).*

### Figure 04 — Checker: type system and declarations

![UML class diagram and activity diagram for the Phyx checker](../assets/diagrams/04-checker-type-system-and-declarations.en.svg)

*Figure 04. The checker's shared state (`Strs`, `Ast`, `Tys`, `Tir`) and the
declaration phases that populate it. See [Compiler internals](compiler-internals.md)
and [Memory model](memory-model.md).*

## 2. Memory and runtime

### Figure 05 — Ownership, exclusive access, and pure functions

![State machine and decision tables for ownership, exclusive access, and pure functions](../assets/diagrams/05-checker-ownership-exclusive-access-and-pure-functions.en.svg)

*Figure 05. The ownership state machine for `[*]T` and the decision tables used
for exclusive-access and purity checks. See [Memory model](memory-model.md).*

### Figure 06 — IR, memory layout, and ABI

![Byte-level memory layout and ABI word layout](../assets/diagrams/06-ir-memory-layout-and-abi.en.svg)

*Figure 06. Linear-memory regions, byte-level type layout, and the Wasm ABI word
layout. See [Memory model](memory-model.md).*

### Figure 07 — Wasm generation and runtime

![UML component diagram and allocator state machine for Wasm generation and runtime](../assets/diagrams/07-wasm-generation-and-runtime.en.svg)

*Figure 07. How `gen/` and `wasm/` produce, validate, encode, decode, and execute
a `Wasm.Module`, and how the heap allocator moves between free lists and the
bump pointer. See [Compiler internals](compiler-internals.md).*

## 3. Native targets and images

### Figure 08 — Native backend skeleton and RV32 machine

![UML component diagram and CPU block diagram for the native backend skeleton and RV32 machine](../assets/diagrams/08-native-backend-skeleton-and-rv32-machine.en.svg)

*Figure 08. The shared `codegen` skeleton, the RV32 backend components, and the
emulator's CPU blocks. See [Targets and self-hosting](targets.md).*

### Figure 09 — AArch64, RV64, and x86-64 backends and image containers

![Target matrix and container layout diagrams for AArch64, RV64, and x86-64](../assets/diagrams/09-aarch64-rv64-x86-64-backends-and-image-containers.en.svg)

*Figure 09. Target-specific register frames, emitters, runtime support, and the
ELF64, Mach-O, Multiboot, and CodeSign image layouts. See
[Targets and self-hosting](targets.md).*

## 4. Execution, tooling, and delivery

### Figure 10 — Reference interpreter and observability

![UML sequence diagram of the reference interpreter and a trace diagram for observability](../assets/diagrams/10-reference-interpreter-and-observability.en.svg)

*Figure 10. A reference-interpreter call sequence and the side-table lookup that
turns a `PC` or trap frame into a source location. See
[Observability](observability.md).*

### Figure 11 — Toolchain driver and host boundary

![UML component diagram and sequence diagram for the Phyx toolchain driver and host boundary](../assets/diagrams/11-toolchain-driver-and-host-boundary.en.svg)

*Figure 11. How the CLI, host driver, pipeline, tools, `sys/Sys`, and `Host`
fit together, and the `phx build` call sequence. See [Toolchain](toolchain.md).*

### Figure 12 — Standard library and optional libraries

![UML component dependency diagram of the standard library and optional root modules](../assets/diagrams/12-standard-library-and-optional-libraries.en.svg)

*Figure 12. The `std/` modules, their actual dependencies, and the optional
`Int64.phx` and `Float64.phx` root modules. See
[Modules and standard library](modules-and-stdlib.md).*

### Figure 13 — Bootstrap seed and release pipeline

![UML activity diagram and artifact flow for the bootstrap seed and release pipeline](../assets/diagrams/13-bootstrap-seed-and-release-pipeline.en.svg)

*Figure 13. The seed-to-fixed-point bootstrap loop and the release artifact flow
for a tagged build. See [Targets and self-hosting](targets.md).*

## 5. Verification and Agent Skill

### Figure 14 — Verification system and Agent Skill architecture

![UML component diagram and traceability matrix for verification and the Agent Skill](../assets/diagrams/14-verification-system-and-agent-skill-architecture.en.svg)

*Figure 14. The assurance components from specification to executable evidence
and formal obligations, plus the INV-01…INV-12 traceability matrix and the
Agent Skill. See [Verification and testing](verification.md) and
[Agent skills](skills.md).*

## Diagram sources

The editable draw.io sources and the full-size exports are in
[`lang/docs/diagrams/`](https://github.com/yyun543/phyx-lang/tree/main/lang/docs/diagrams).
Every diagram is generated from a script under `lang/docs/diagrams/tools/` and can be
re-exported as SVG and PNG. The documentation embeds the SVG versions from
`lang/docs/assets/diagrams/`.
