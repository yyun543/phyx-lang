# Operator scripts

These scripts build, verify, and release Phyx. They are tooling for
maintainers; the language itself is under `lang/` and is self-hosted.

## Requirements

- **Build from the seed:** `qemu-system-riscv32` on `PATH` (or set
  `PHYX_QEMU`).
- **Tests:** a built native `phx`, or `PHX=/path/to/phx`.
- **VS Code extension packaging:** Node.js 22+ (only for that artifact).

## Bootstrap

```sh
scripts/build-phx.sh [target]        # seed -> out/phx-<target>
scripts/check-selfhost.sh [target]   # seed -> stage 1 -> stage 2 -> stage 3; stage 2 == stage 3
scripts/test.sh [target]             # check, format, seed, tests, rejects, examples, quickstart
scripts/verify.sh [target]           # check-selfhost + test + all backends + skill
```

Targets: `x86_64-macos`, `aarch64-macos`, `x86_64-linux`, `aarch64-linux`.
With no target, the host target is used.

**Development shortcut.** If QEMU is unavailable but a self-hosted `phx` already
exists, `PHX_BOOTSTRAP=out/phx-x86_64-macos scripts/check-selfhost.sh` treats
that binary as stage 1 and still verifies `stage 2 == stage 3`. Release and CI
must use the seed (no `PHX_BOOTSTRAP`).

## Other scripts

```sh
scripts/sync-std.sh        # copy compiler/std -> tests/std after std changes
scripts/sync-diagram-assets.sh  # copy exported diagram SVGs -> lang/docs/assets
scripts/build-seed.sh      # PHX=out/phx-<target> scripts/build-seed.sh
scripts/build-wasm.sh      # seed -> out/phyxc.wasm (compiler Wasm for browsers)
scripts/release.sh 0.1.0   # four native archives, seed, checksums
scripts/package-vsix.sh    # build and test editors/vscode -> out/vsix/*
scripts/install.sh         # user-facing release installer
scripts/check-rejects.sh   # negative compile tests (lang/tests-reject)
scripts/check-quickstart.sh  # replay the getting-started instructions
scripts/test-backends.sh   # run the Phyx test suite on phyx, interp, rv32
scripts/check-skills.sh   # validate skills/phyx structure, links, and examples
node scripts/check-docs.mjs  # en/zh documentation pairs and lang/ purity
```

## CI

- `.github/workflows/ci.yml` — language on Linux and macOS from the seed,
  fixed-point check, backends, negative tests, docs check, extension tests.
- `.github/workflows/release.yml` — on a `v*` tag, builds all release artifacts
  from the seed and publishes the GitHub release.

The official website is maintained separately and is not part of this
repository or its release artifacts.
