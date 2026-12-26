# Phyx agent skills

Official, tested skills that teach AI coding agents to work on the Phyx language
itself and to build systems/applications in Phyx at author level.

## Layout

```text
skills/
  phyx/
    SKILL.md                 main skill (frontmatter + workflow + routing)
    references/              progressive-disclosure references
      language.md
      memory-and-ownership.md
      standard-library.md
      toolchain-and-targets.md
      compiler-development.md
      testing-and-verification.md
      applications-and-systems.md
      troubleshooting.md
    examples/                self-contained Phyx examples (tested)
    examples-std/            standard-library example (tested with std copied)
    examples-optional/       Int64/Float64 example (tested with libraries copied)
  tests/
    check-skills.mjs         structure, links, content and example tests
```

`skills/phyx/SKILL.md` is the entry point. Agents should load it first and then
read only the reference files relevant to the task (progressive disclosure).

## Install for an agent

Copy the whole `skills/phyx/` directory (including `references/` and `examples/`)
into the skill directory used by your agent. Common locations include:

- Claude Code: `.claude/skills/phyx/` (project) or `~/.claude/skills/phyx/`
- Codex/agent-style tools: `.agents/skills/phyx/` or the tool's documented
  skills folder
- Tools that accept a single skill file: point them at `skills/phyx/SKILL.md`
  and keep the `references/` directory next to it.

The skill frontmatter declares `name: phyx` and a description that triggers on
`.phx` files, `phx` commands, the standard library, targets, the compiler, and
self-hosting work.

## Test the skill

```sh
node skills/tests/check-skills.mjs path/to/phx
# or, from the repository root with a built toolchain:
scripts/check-skills.sh out/phx-x86_64-macos
```

The check validates frontmatter, required sections, relative links, key facts,
absence of external-implementation references, and runs the skill examples
(including the standard-library and optional-library examples in temporary
projects). It is also run by `scripts/verify.sh` and CI.
