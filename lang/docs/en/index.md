# Phyx documentation

Phyx is a compact, memory-safe systems language designed for both people and AI.
Its defining choices are value semantics, second-class references, exclusive
access, single-owner `[*]T`, checked `pure fn`, deterministic `par`, and an
explicit host boundary. The toolchain is self-hosted in Phyx.

## Start with your goal

| Goal | Read |
| --- | --- |
| Install Phyx and run a program | [Getting started](getting-started.md) |
| Learn the language | [Language tour](language-tour.md) |
| Understand values, references, and ownership | [Memory model](memory-model.md) |
| Organize a project and use the standard library | [Modules and standard library](modules-and-stdlib.md) |
| Use the `phx` command | [Toolchain](toolchain.md) |
| Build for another target or bootstrap from the seed | [Targets and self-hosting](targets.md) |
| Work on the compiler | [Compiler internals](compiler-internals.md) |
| Debug diagnostics, traps, and profiling | [Observability](observability.md) |
| Understand tests and the assurance plan | [Verification and testing](verification.md) |
| Give an AI coding agent Phyx context | [Agent skills](skills.md) |

## Architecture at a glance

![C4 container diagram of Phyx: language, compiler, standard library, runtime, and assurance system](../assets/diagrams/01-phyx-language-architecture-semantics-compilation-assurance.en.svg)

*Figure 01. The system view: interface, self-hosted compiler, standard library,
and runtime/targets, supported by the specification and assurance system. For
all 14 diagrams, see [Architecture diagrams](architecture.md).*

## Conventions

- The normative rules live in `lang/spec/` and are published on the website as
  the **Reference** section.
- Code identifiers, commands, and type names are written as code; prose uses the
  same terms as the implementation (`token`, `side table`, `trap`, `move`,
  `owner`).
- Phyx is pre-1.0. Breaking changes are recorded in the changelog.

## Where to go next

- New to the language: [Getting started](getting-started.md) →
  [Language tour](language-tour.md) → [Memory model](memory-model.md).
- New to the codebase: [Architecture diagrams](architecture.md) →
  [Compiler internals](compiler-internals.md) → [Toolchain](toolchain.md).
