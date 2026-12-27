# Observability

Phyx reports *what went wrong, where, and how to fix it* without charging the
generated program for that information. Diagnostics, `trap` locations, and
profile samples are separate from the compiled bytes.

## At a glance

| To see… | Use |
| --- | --- |
| All compile-time errors in a project | `phx check [dir] [--json]` |
| A runtime `trap` and its source location | `phx run [dir] --entry name` |
| Instruction counts per function and line | `phx prof [dir] --entry name` |
| Why a test failed | `phx test [dir]` |
| Why debug data does not change the binary | [How a location is reconstructed](#how-a-location-is-reconstructed) |

## Compile-time diagnostics

`phx check` reports every error it can find in one pass, rather than stopping at
the first. Diagnostics have the form `file:line: message` and name the fix when
the language differs from familiar alternatives:

- `unknown name x (did you mean y?)`;
- `this function has 2 parameters: (a: i32, b: i32)`;
- a missing `mut` at the call site;
- `let b = a` where `a` is `[*]T`, suggesting `vec.copy(a)` or `move a`;
- overlapping `mut` arguments, naming both access paths;
- Rust-style array syntax with a suggestion to write `[N]T`;
- a frame size that exceeds the stack region, with both numbers and three
  remedies.

`phx check --json` prints the same diagnostics as structured objects.

## Traps

A `trap` stops the program and reports a kind: `unreachable`, `divide by zero`,
`out of bounds memory access`, `integer overflow`, or `call stack exhausted`.
The reference interpreter and the toolchain also report the source location and
call stack:

```text
Main.f line 3 (called from Main.main line 9)
```

For an index `trap`, the reference interpreter also shows the valid range, for
example `index 9 out of range 0..4`. For a failed assertion it includes the
condition and the optional message. All compiled backends produce the same
location format.

## How a location is reconstructed

![UML sequence diagram of the reference interpreter and a trace diagram for observability](../assets/diagrams/10-reference-interpreter-and-observability.en.svg)

*Figure 10. The reference interpreter records the first `trap` and returns an
`Outcome`; when formatting that outcome, `Place` reads the call chain.
`Symbols.where` and `Symbols.trapSite` map a `PC` or `trap` frame through a side
table to the same source-location format used by the native paths.*

Debug information — function names, line numbers, and source ranges — is stored
in side tables. It is not emitted into the generated binary. Adding or removing
debug information changes not a single byte of the Wasm module or native image;
the test suite verifies this. Locations are reconstructed only when a `trap`
occurs or a profile sample is reported.

Side tables are built while the compiler emits code: `Translate.Out` records
`funcAddr`, frames, `lineAddr`, and `lineVal`; `Wasm` function names and the
`ref` interpreter's function/line stacks provide the runtime views. The native
and reference paths share one location format.

## Profiling

`phx prof <dir> --entry Main.main` runs the program on the RV32 emulator and
prints RV32 instruction counts per function and per line. Instruction counts are
deterministic, so profiling the same input is reproducible.

Use `phx prof` to identify hot loops before considering SIMT or native
optimizations. A function's share of instructions is directly comparable across
backends of the same program. The `phx prof` trace is also a side-table lookup:
it samples a `PC`, resolves the enclosing function/line through `Symbols.sample`,
and accumulates deterministic counters.

## Determinism

Phyx programs have no access to wall-clock time and no thread scheduling.
Randomness and external inputs enter only through `extern fn` host calls
(`Host`), so a program that imports none is fully deterministic. `par` is
specified to be order-independent and is currently evaluated serially; a future
parallel backend must not change its results.

## Reading a failed test

`phx test` prints one line per failure:

```text
FAIL module test name: Main.f line 7 (assert x == 3: one plus one is not three)
```

When a test fails, the toolchain reruns it in the reference interpreter to
obtain the detailed message. Passing tests do not pay this cost.

## Read next

- [Toolchain](toolchain.md) — commands and diagnostic formats.
- [Compiler internals](compiler-internals.md) — the reference interpreter and
  `Wasm` model.
- [Verification and testing](verification.md) — tests that check location
  parity and debug-byte stability.
