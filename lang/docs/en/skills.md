# Agent skills

Phyx ships an official Agent Skill in `skills/phyx/`. It gives coding agents the
same working model, rules, and checklists a Phyx author uses for language and
application work. Its place in the assurance system is shown in
[Figure 14](architecture.md) and explained in [Verification and testing](verification.md).

## What the skill covers

- **Language use** — types, operators, modules, patterns, `par`, `Result`,
  generics, and tests
- **Memory and ownership** — value semantics, second-class references, exclusive
  access, `move`, `vec.copy`, and stack/heap limits
- **Standard library** — `Text`, `Result`, maps, `Json`, `Bytes`, hashes, and the
  optional `Int64`/`Float64` libraries
- **Toolchain and targets** — `phx` commands, `phx.json`, native images, QEMU,
  the RV32 seed, and installation
- **Compiler development** — pipeline layers, source map, data model, change
  recipes, seed rules, and review checklists
- **Verification** — positive and negative tests, backend matrix, quickstart,
  self-host fixed point, and formal-verification obligations
- **Applications and systems** — project layout, deterministic design, host
  boundary, resource limits, profiling, and architecture patterns
- **Troubleshooting** — common diagnostics and fixes

The skill uses progressive disclosure: `SKILL.md` is the entry point and points
to only the reference files needed for the current task.

## Install

Copy the whole `skills/phyx/` directory (including `references/` and `examples/`)
into the skills directory of your agent, for example:

```text
.claude/skills/phyx/
.agents/skills/phyx/
~/.claude/skills/phyx/
```

Tools that accept a single skill file can point at `skills/phyx/SKILL.md`, with
the `references/` directory kept beside it. The frontmatter declares
`name: phyx` and triggers on `.phx` work, `phx` commands, the standard library,
targets, the compiler, and self-hosting tasks.

## Verify the skill

```sh
node skills/tests/check-skills.mjs out/phx-x86_64-macos
# or
scripts/check-skills.sh out/phx-x86_64-macos
```

The check validates the skill structure, frontmatter, relative links, required
language facts, absence of external-implementation references, and runs the
runnable examples on `phyx`, `interp`, and `rv32`, plus the standard-library and
optional-library examples in temporary projects. It is part of `scripts/verify.sh`
and CI.

See the source and examples at
<https://github.com/yyun543/phyx-lang/tree/main/skills/phyx>.

## Suggested prompts

- "Add a new checked language rule to the Phyx compiler, including spec, tests,
  docs, and verification obligations."
- "Write a deterministic JSON-processing application in Phyx and test it on all
  backends."
- "Review this Phyx program for ownership, exclusive-access, purity, and
  determinism issues."
- "Build a small compiler pass and update the self-hosted fixed point."

The skill is guidance and tested examples, not a substitute for running
`phx check`, `phx test`, and the verification gates in the repository.

## Read next

- [Verification and testing](verification.md) — the gates the skill describes.
- [Architecture diagrams](architecture.md) — the system and assurance map.
- `skills/phyx/SKILL.md` — the skill entry point.
