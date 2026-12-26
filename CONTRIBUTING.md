# Contributing to Phyx

Thanks for helping make Phyx better.

## Ground rules

- `lang/` contains **only Phyx sources**, documentation, the specification, and
  the bootstrap seed. Do not add TypeScript, JavaScript, or npm packages there.
  Operator scripts live in `scripts/`.
- `editors/vscode/` is the editor extension. It may contain JSON and small
  script files, but no TypeScript sources.
- The source of truth for the implementation is the self-hosted Phyx compiler
  in `lang/compiler`. There is no second implementation in this repository.
- Keep changes focused. If you change the language, update the specification
  and the Phyx test suite in the same change.
- Sign off your commits with `git commit -s` (Developer Certificate of Origin).

## Development setup

You need:

- a C toolchain only if you build release archives;
- QEMU (`qemu-system-riscv32`) to run the bootstrap seed;
- Node.js 22 or newer **only** for the VS Code extension in
  `editors/vscode/`. Building or using Phyx itself never needs Node.

Build a native `phx` from the seed:

```sh
scripts/build-phx.sh x86_64-linux      # or any supported target
./out/phx --help
```

To use `phx` from your shell, add `out/` to `PATH` or copy the binary.

## The change loop

1. Edit `.phx` sources under `lang/`.
2. Format: `phx fmt lang`.
3. Run the language tests: `phx test lang/tests`.
4. Run the self-hosting check:

   ```sh
   scripts/check-selfhost.sh <host-target>
   ```

   This rebuilds the toolchain with the seed and verifies the fixed point.
   (The combined CI entry point is `scripts/verify.sh`.)
5. If you changed the host interface (`sys/Sys.cn` extern functions), rebuild
   two generations of the seed as described in
   `lang/compiler/seed/README.md`.
6. If you changed the language or standard library, update:
   - `lang/spec/`
   - the affected test blocks under `lang/tests/`
   - the documentation under `lang/docs/` in **both** `en/` and `zh/`
   - `CHANGELOG.md`

## Commit messages

Use the imperative mood and a short subject, for example:

```text
check: reject an empty match arm
docs: document the move rule
```

Prefixes such as `check:`, `gen:`, `cli:`, `docs:`, `web:`, `editors:` are
welcome but not required.

## Review and decisions

Small fixes are reviewed by a maintainer. Language changes should start as an
issue or an RFC in `lang/docs/rfcs/`; see `GOVERNANCE.md`.

## Licensing

By contributing, you agree that your contributions are licensed under the
[MIT License](LICENSE) and that you have the right to submit them.
