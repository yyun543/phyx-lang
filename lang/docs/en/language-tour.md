# Language tour

This page covers the parts of Phyx that most programs need. It is a tour, not
the full grammar: the normative rules are in `lang/spec/`, and the ownership
model is explained in [Memory model](memory-model.md). The system view is in
[Architecture diagrams](architecture.md).

## The mental model

- Values copy; `mut` parameters borrow the caller's variable for one call.
- `[]T` and `str` are call-scoped views; they cannot be stored or returned.
- `[*]T` has one owner; use `move` to transfer it and `vec.copy` to deep-copy.
- `pure fn` checks effects; `par` is deterministic and index-driven.
- Errors use `Result` and `try`; tests are ordinary `test` blocks.

## Scalar types

`i8 i16 i32 i64 u8 u16 u32 u64 bool char f32`, plus `int` as an alias for `i32`
and `usize` as an alias for `u32`. `f64` and operations on 64-bit integers are
provided by library modules (`Float64.phx` and `Int64.phx`).

Integer arithmetic wraps on overflow. `>>` performs an arithmetic shift on
signed types and a logical shift on unsigned types. Integer and floating-point
values do not mix; convert explicitly with `f32(x)` or `i32(x)`. `i32(f32)`
saturates, and NaN converts to 0.

## Declarations

```phyx
const LIMIT: i32 = 100
var counter: u32 = 0

struct Point { x: f32, y: f32 }

enum Shape {
  Circle(f32),
  Rect(f32, f32),
  Empty
}

pub pure fn area(s: Shape) f32 {
  match s {
    Shape.Circle(r) => return 3.14159 * r * r
    Shape.Rect(w, h) => return w * h
    Shape.Empty => return 0.0
  }
}
```

- `let` bindings are immutable; `var` bindings are mutable.
- Both `let` and `var` require an initializer.
- Fixed-size arrays have type `[N]T`, with the length first. A repeat literal is
  written `[0; 64]`.
- Slices `[]T` and strings `str` are views. They may only be parameters and
  arguments; they cannot be stored in variables or fields, or returned.
- Enums may carry data. `match` must be exhaustive and supports `_`, `a | b`,
  and integer ranges `lo..=hi`.

## Functions

```phyx
fn scale(mut v: Point, k: f32) {
  v.x *= k
  v.y *= k
}

var p = Point{x: 1.0, y: 2.0}
scale(mut p, 3.0)
```

Parameters are read-only by default. A `mut` parameter grants write access to
the caller's variable; the call site repeats `mut`, making the mutation
explicit.

`pure fn` is checked by the compiler: the function cannot read or write module
variables, call `extern fn`, or call non-pure functions. `mut` parameters are
permitted in a pure function because value semantics make the mutation local
in effect.

Function values have type `fn(T) R` and may refer only to top-level `pure fn`
functions. They cannot capture local variables.

## Control flow

```phyx
if x > 0 {
  ...
} else if x == 0 {
  ...
} else {
  ...
}

while x < 10 { x += 1 }

for i in 0..10 { ... }          // i = 0, 1, ..., 9
for x in xs { ... }             // elements of an array, slice, or [*]T
for c in "héllo" { ... }        // Unicode scalar values
```

`if` and `match` are statements, not expressions. `break` and `continue` are
available in loops. A `match` arm may be a block or a single statement.

## Operators

Phyx has five precedence levels, following the structure of Go:

| Level | Operators |
| --- | --- |
| 5 | `*` `/` `%` `<<` `>>` `&` |
| 4 | `+` `-` `|` `^` |
| 3 | `==` `!=` `<` `<=` `>` `>=` (non-chaining) |
| 2 | `&&` |
| 1 | `||` |

Thus `x & 1 == 0` means `(x & 1) == 0`. Comparisons do not chain: `1 < x < 3` is
a compile error. `^` is bitwise XOR.

## Strings and text

`str` is a UTF-8 view: `"héllo"` has byte length 6, indexing yields a byte, and
`for c in s` yields Unicode scalar values as `char`. Owned mutable text is
`[*]u8`; `vec.copy("abc")` produces such a value. The standard library's `Text`
module provides concatenation, comparison, validation, parsing, and formatting.

## Dynamic arrays

```phyx
var v: [*]i32 = []
vec.push(mut v, 42)
let x = vec.pop(mut v)
let w = vec.copy(v)
```

A `[*]T` has a single owner and is released by the compiler. Copying requires an
explicit `vec.copy`; ownership is transferred with `move x`. The state machine
and decision tables are in [Memory model](memory-model.md) and
[Figure 05](architecture.md).

## Tabulation with `par`

```phyx
let squares = par i in 0..8 { i * i }
```

The result is `[8]i32`, where element `i` equals the expression evaluated at
`i`. Bounds must be compile-time constants, and the body is checked as pure.
The current implementation evaluates `par` serially; the specification requires
the result to be independent of evaluation order.

## Error handling

Phyx has no exceptions. `Result(T, E)` is a parameterized module, and `try`
returns an error to the caller:

```phyx
use Num = std/Result(i32, i32)

fn half(n: i32) Num.R {
  if n % 2 != 0 { return Num.R.Err(1) }
  return Num.R.Ok(n / 2)
}

fn quarter(n: i32) Num.R {
  let h = try half(n)
  return Num.R.Ok(h / 2)
}
```

## Tests

A `test "name" { ... }` block defines a test. A failed `assert` raises an
`unreachable` `trap`. Test blocks are compiled only when the toolchain is asked
to run tests.

## Where to go next

- [Memory model](memory-model.md) — ownership, exclusive access, purity, and layout
- [Modules and standard library](modules-and-stdlib.md) — projects and reusable modules
- [Toolchain](toolchain.md) — commands and backends
- [Architecture diagrams](architecture.md) — the 14 diagrams
