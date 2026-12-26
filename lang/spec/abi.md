# ABI and host interface

## Wasm target

- Memory is one linear memory, exported as `memory`. Memory size and page
  limits are chosen at compile time (`maxPages`, default 256).
- Every exported Phyx function is exported under its `Module.fn` name.
  `pub fn main` in `Main` is also exported as `main`.
- Scalars are passed by value. Aggregates and `mut` scalars are passed by
  address. Slices and `str` are passed as two `i32` values (address, length).
  A function returning an aggregate takes a hidden first parameter: a pointer
  to the result location.
- `extern fn` declarations become Wasm imports from the `host` module, named
  `Module.fn` (for example `sys/Sys.<name>` or `host/Host.<name>`).
- Evaluation order is left to right as in [semantics.md](semantics.md).
- Strings and constants live in the data segment; the module's data area ends
  at the value reported by the compiler. Debug line information is kept in a
  side table and does not change the bytes of the Wasm or of native images.

Trap kinds are stable test-visible identifiers: `unreachable` (failed `assert`
and heap exhaustion), `divide by zero`, `out of bounds memory access`,
`integer overflow` (for a signed division overflow such as `INT_MIN / -1`), and `call stack exhausted`. Only the reference
interpreter adds human-readable locations and reasons; all compiled backends
report the same location format from side tables.

## Native targets

The same Wasm module is translated to RV32, AArch64, RV64, or x86-64 and
wrapped in an executable container:

| Target | Environment |
| --- | --- |
| `rv32` | flat image at `0x80000000`, bare metal, RISC-V semihosting |
| `aarch64` | flat image, bare metal, semihosting |
| `rv64` | flat image, bare metal, semihosting |
| `x86_64` | flat Multiboot image, bare metal, COM1 + isa-debug-exit |
| `*-linux` | static ELF64, Linux syscalls |
| `*-macos` | Mach-O, ad-hoc signed, libSystem |
| `aarch64-macos`, `x86_64-macos` | macOS user space |

Native images use a fixed linear memory for the guest (chosen with `--ram`,
in MiB); a program cannot ask for more at run time under semihosting/bare
metal.

## Host interfaces

The standard host interface `sys/Sys` (used by the toolchain) exposes file
I/O and directory operations through a small set of `extern fn`s; the host is
provided by the platform (macOS, Linux, QEMU semihosting) or by a test shim.

The program-facing `Host` interface (in `host/Host.phx`) has nine calls for
request/response I/O and non-deterministic inputs: `recv`, `send`, `now`,
`random`, `log`, `peek`, `start`, `wait`, `take`. A program that imports them
receives them from the host; the pure language subset does not depend on them.
Host calls are the declared boundary for non-determinism; tests can supply a
deterministic host.

`Host.send`/`recv` operate on byte buffers. The host driver used by the
playground and by tests sends a compile request as described in
`compiler/README.md` and receives a Wasm module or diagnostics.
