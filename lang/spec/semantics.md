# Semantics

## Evaluation

- Expressions evaluate left to right.
- Assignment first evaluates the left-hand location (including bounds checks),
  then the right-hand side, then stores. For compound assignment the left
  location is evaluated once.
- Statements execute in order. `if` and `match` choose one branch; `while` and
  `for` repeat until the condition or range ends.
- Integer arithmetic wraps on overflow. Division and remainder by zero trap.
  Indexing a slice, array, or `[*]T` out of range traps. `vec.pop` on an empty
  dynamic array traps. `assert` failure traps.
- Stack overflow and exceeding the configured heap limit trap. The exact moment
  a heap limit is reached is implementation-defined; the language guarantees a
  trap when it is exceeded.
- A trap aborts the program. The reference interpreter additionally reports a
  location and reason; all backends report the same trap kind.

## Purity

`pure fn` declarations are checked by the compiler:

1. They do not read or write module-level `var`.
2. They do not call `extern fn`.
3. They only call `pure fn` functions and function values.

`mut` parameters are allowed in a pure function: with value semantics a call
`f(mut m, e)` is indistinguishable to the caller from `m = f(m, e)`.

## Tabulation and concurrency

`par i in lo..hi { e }` has type `[hi-lo]T`. The loop bounds must be compile-time
constants. The body is checked as pure: it may not call functions with `mut`
parameters and may not use `vec.*` operations. Each element depends only on the
index and read-only data, so any evaluation order gives the same result. The
current implementation evaluates serially; a parallel backend is not part of
the 0.1 language.

## Matching

`match` must cover every variant of the scrutinee enum (or, for integers, the
compiler checks the listed patterns; a wildcard or range may be required). Arms
may bind payload values by position. Patterns are matched in order.

## Module-level state

Module `var`s are globals, initialized before any function runs. A function
receiving a module variable by address is checked across the call graph: the
callee and everything it calls may not access that variable by name.

## Tests

`test "name" { ... }` is a top-level form. It defines an exported, parameterless
function named `test name` in the module. Test blocks are not compiled unless
the toolchain is asked to compile tests. `assert(cond)` and
`assert(cond, "message")` trap with `unreachable` when the condition is false;
the toolchain uses the message when reporting a failure.

## Compile-time guarantees

The compiler rejects: out-of-bounds constant indices, uninitialized locals,
missing initializers, non-exhaustive `match`, unknown names, type mismatches,
uses of moved dynamic arrays, overlapping `mut` arguments, impure calls from
`pure fn`, and frames larger than the whole stack region.
