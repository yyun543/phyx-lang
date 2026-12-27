# Phyx

**Official website: <https://phyx-lang.com/>** · [Documentation](https://phyx-lang.com/docs/) · [Architecture diagrams](https://phyx-lang.com/docs/architecture) · [Playground](https://phyx-lang.com/playground) · [Downloads](https://phyx-lang.com/downloads/) · [English](README.md) · [简体中文](README.zh-CN.md)

Phyx is a compact, memory-safe systems programming language built for both
people and AI.

> **PHYX Harmonizes You & X** — human intuition and AI-generated code align under
> one deterministic grammar. *Memory-safe, fearless concurrency, and deterministic
> semantics built for both human clarity and AI synthesis.*

- **Memory safety without a garbage collector.** Values are copied; references
  are second-class; the only heap-allocated objects are owned dynamic arrays
  whose lifetimes the compiler determines.
- **Deterministic by design.** The compiler checks `pure fn`. Concurrency is
  expressed with index-based `par` expressions, where data races cannot be
  written. Execution is deterministic; a parallel backend is not implemented yet.
- **Self-hosted.** The compiler, command-line tool, standard library, backends,
  formatter, profiler, and emulator are written in Phyx. The RV32 seed rebuilds
  the complete toolchain from source.
- **Multiple targets.** Wasm, RV32, RV64, AArch64, and x86-64; bare-metal, Linux,
  and macOS images.
- **Built-in observability.** Line-accurate traps and call stacks, an
  instruction-level profiler, and diagnostics that explain how to fix the
  problem.

Phyx is pre-1.0. Syntax and semantics may change between minor releases.

## Repository layout

| Path | Contents |
| --- | --- |
| `lang/` | The language: self-hosted compiler and `phx` command, standard library, Phyx-native tests, specification, and documentation. It contains only Phyx sources, plus the specification, documentation, and bootstrap seed. |
| `editors/vscode/` | The Phyx VS Code extension. |
| `skills/` | Official Agent Skill (`skills/phyx/`) with language, toolchain, compiler, and testing guidance plus tested examples. |
| `scripts/` | Bootstrap, test, and release tooling (operator scripts, not language code). |
| `lang/docs/diagrams/` | Architecture diagrams: editable draw.io sources, SVG/PNG exports, and generator scripts. |

The official website and playground are maintained separately at
<https://phyx-lang.com/>. They are not part of this repository's release
artifacts.

Release artifacts are **native self-hosted `phx` binaries for macOS and Linux**,
plus the platform-neutral RV32 seed.

## Install

Native binaries for macOS and Linux are available from the
[downloads page](https://phyx-lang.com/downloads/). Install with:

```sh
curl -fsSL https://phyx-lang.com/install.sh | sh
```

The script selects the archive for your platform, verifies it against
`SHA256SUMS`, and installs `phx` to `~/.local/bin`. The VS Code extension is
available as `phyx-0.1.0.vsix` on the same downloads page.

## Your first program

```sh
mkdir hello && cd hello
cat > Main.phx <<'EOF'
pub pure fn checksum(s: str) i32 {
  var sum = 0
  for c in s { sum += i32(c) }
  return sum
}

pub fn main() i32 {
  return checksum("hello, world")
}

test "hello, world" {
  assert(checksum("hello, world") == 1160)
}
EOF
phx check .
phx run . --entry Main.main   # prints 1160
```

See the [documentation](https://phyx-lang.com/) for the language guide,
reference, standard library, and toolchain. The visual map starts at
[Architecture diagrams](https://phyx-lang.com/docs/architecture).

## Build from source

The bootstrap seed `lang/compiler/seed/phx.bin` is a flat RV32 image that runs
under QEMU. It requires only QEMU; no other implementation of Phyx is needed.
Use it to build a native `phx`:

```sh
scripts/build-phx.sh x86_64-macos      # or aarch64-macos, x86_64-linux, aarch64-linux
```

See [scripts/README.md](scripts/README.md) for requirements and checks.

## Testing

```sh
phx test lang/tests
```

The test suite is Phyx-native. It includes positive tests, negative compile
tests (`lang/tests-reject`), a backend matrix, the self-hosting fixed point, and
the getting-started smoke test; see [Verification and testing](https://phyx-lang.com/docs/verification).

## Agent skills

The official skill lives at [`skills/phyx/`](skills/phyx/SKILL.md). It teaches
coding agents the Phyx language rules, ownership model, standard library,
toolchain, compiler architecture, verification workflow, and application
patterns, with runnable examples tested on every backend. Install instructions
and the validation command are in [`skills/README.md`](skills/README.md).

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md) before sending a change. Phyx uses the
[Developer Certificate of Origin](https://developercertificate.org/); sign off
your commits with `git commit -s`.

- [Code of conduct](CODE_OF_CONDUCT.md)
- [Security policy](SECURITY.md)
- [Governance](GOVERNANCE.md)
- [Getting help](SUPPORT.md)

## License

Phyx is released under the [MIT License](LICENSE).

Copyright (c) 2026 MEGTech.
