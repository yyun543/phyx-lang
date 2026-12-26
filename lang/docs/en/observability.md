# Observability

Phyx reports *what went wrong, where, and how to fix it*, without charging the
generated program for that information.

## Compile-time diagnostics

`phx check` reports every error it can find in a single pass, rather than
stopping at the first. Diagnostics have the form `file:line: message` and name
the fix when the language differs from familiar alternatives:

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

A trap stops the program and reports a kind: `unreachable`, `divide by zero`,
`out of bounds memory access`, `integer overflow`, or `call stack exhausted`.
The reference interpreter and the toolchain also report the source location and
call stack:

```text
Main.f line 3 (called from Main.main line 9)
```

For an index trap, the reference interpreter also shows the valid range, for
example `index 9 out of range 0..4`. For a failed assertion it includes the
condition and the optional message. All compiled backends produce the same
location format.

Debug information — function names and line numbers — lives in side tables, not
in the generated binary. Adding or removing it changes not a single byte of the
Wasm module or native image; the test suite verifies this. Locations are
reconstructed only when a trap occurs.

## Profiling

`phx prof <dir> --entry Main.main` runs the program on the RV32 emulator and
prints RV32 instruction counts per function and per line. Instruction counts are
deterministic, so profiling the same input is reproducible.

Use `phx prof` to identify hot loops before considering SIMT or native
optimizations. A function's share of instructions is directly comparable across
backends of the same program.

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
