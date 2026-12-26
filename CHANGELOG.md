# Changelog

All notable changes to Phyx are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and Phyx follows [Semantic Versioning](https://semver.org/spec/v2.0.0.html).
Before 1.0, minor releases may contain breaking changes to the language or
toolchain.

## [0.1.0] - 2026-12-26

The first public snapshot of Phyx. Pre-1.0: syntax and semantics may change in
minor releases.

### Added

- Standalone repository with the language under `lang/`: self-hosted compiler
  and `phx` command, standard library, specification, Phyx-native conformance
  tests, and bilingual documentation.
- Native self-hosted `phx` binaries for macOS and Linux (x86-64 and arm64),
  built from the committed RV32 seed.
- RV32 seed `lang/compiler/seed/phx.bin` with a documented fixed-point check.
- Verification scaffolding: `lang/formal/` obligation catalogue, negative compile
  tests in `lang/tests-reject/`, a backend matrix script, and a getting-started
  smoke test.
- Official Agent Skill in `skills/phyx/` with language, toolchain, compiler,
  application, and troubleshooting references plus tested examples and a
  validation harness.
- VS Code extension (`editors/vscode`) with syntax highlighting, brackets,
  indentation, and grammar tests.
- Bilingual website and playground (maintained separately): the playground
  compiles and runs pure Phyx programs in the browser with a Wasm build of the
  self-hosted compiler.
- MIT license, governance, security, contribution, and support documents,
  issue templates, and CI/release workflows.
- Branding: **PHYX Harmonizes You & X** — memory-safe, fearless concurrency,
  and deterministic semantics built for both human clarity and AI synthesis.

### Known limits

- No package manager, no language server, no Windows native target.
- `par` is serial; no parallel backend yet.
- macOS binaries are ad-hoc signed; public distribution requires signing and
  notarization.
- No machine-checked proofs yet; the obligation catalogue is in `lang/formal/`.
- The `par` form is evaluated serially.
