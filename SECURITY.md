# Security policy

Phyx is pre-1.0 and has not been independently audited. Do not use it for
safety-critical software or for running hostile code without an independent
review.

## Supported versions

Only the latest 0.x release receives security fixes.

## Reporting a vulnerability

Please do not open a public issue for a suspected vulnerability.

- Prefer GitHub's private vulnerability reporting on this repository
  (Security tab → Report a vulnerability).
- If that is unavailable, email security@phyx-lang.com.

Include, when possible:

- the affected version or commit;
- the host platform and build target;
- a minimal reproducing program or command;
- the impact you believe is possible;
- whether you want to be credited.

We aim to acknowledge reports within three business days. This is a volunteer
project; timelines are best effort.

## Scope

In scope:

- the Phyx compiler, checker, and code generator;
- the `phx` command-line tool;
- the standard library;
- the Wasm decoder, validator, interpreter, and the RV32, AArch64, RV64, and
  x86-64 backends;
- executable containers (ELF, Mach-O, Multiboot) and code signing produced by
  the toolchain;
- the VS Code extension in `editors/vscode/`.

Out of scope:

- programs written by users;
- third-party hosts and QEMU;
- denial of service caused by compiling deliberately adversarial input, unless
  it breaks an isolation or memory-safety property the documentation promises.

## What the language promises

Phyx promises memory safety within a program: no out-of-bounds access, dangling
references, uninitialized values, null pointers, or type confusion. The
compiler and runtime are the trusted computing base; a defect there can break
that promise. See `lang/docs/` for the exact boundaries and known limitations.
