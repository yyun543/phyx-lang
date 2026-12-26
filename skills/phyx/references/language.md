# Phyx language reference

Normative source: `lang/spec/` and `lang/docs/en/language-tour.md`.

## Source, comments, modules

- A `.phx` file is one module. Its module name is the path from the project root
  without `.phx` (`util/Math.phx` → `util/Math`).
- Source is UTF-8. Comments are `// ...` and non-nested `/* ... */`.
- Line breaks end statements; explicit `;` also works. A binary operator at the
  start of a continuation line does not join the previous line.
- `pub` makes an item visible to other modules. Imports are explicit:
  `use Math = util/Math`, `use Text = std/Text`.
- Only 21 keywords are reserved: `break const continue else enum extern false fn
  for if in let match mut pub pure return struct true var while`. Contextual
  words such as `module`, `use`, `par`, `try`, `move`, `test`, `len`, `trap`,
  `assert` are recognized by shape or position.

## Literals and scalar types

```phyx
let n: i32 = 42
let h: u32 = 0xff_ff
let b: bool = true
let c: char = 'A'
let f: f32 = 1.5e2
let s: str = "hello, 世界"
let arr = [1, 2, 3]
let zeros = [0; 64]
```

Types: `i8 i16 i32 i64 u8 u16 u32 u64 bool char f32`, with `int` = `i32` and
`usize` = `u32`. `i64`/`u64` and `f64` require the libraries from `lang/library/`
copied to the project root; see `standard-library.md`.

Integer arithmetic wraps. `>>` is arithmetic on signed types and logical on
unsigned types. Integer and float do not mix; convert explicitly. `i32(f32)`
saturates (NaN → 0). `f32.bits(x)`/`f32.from_bits(u)` expose bit patterns.
`f32` has one rounding mode (nearest, ties-to-even), subnormals, and canonical
NaN `0x7fc00000`.

Strings are UTF-8 views: `len(s)` is bytes; `s[i]` is a byte; `for c in s` yields
Unicode scalar values as `char`. `vec.copy("abc")` creates owned text (`[*]u8`).

## Aggregates and views

- Structs and enums are values. Struct literal: `Point{x: 1, y: 2}`.
- Enums: `enum Shape { Circle(f32), Rect(f32, f32), Empty }`; payloads are
  positional. `match` must be exhaustive.
- Fixed arrays `[N]T` are values; assignment copies.
- Slices `[]T` and `str` are `(address, length)` views and may only be parameters
  or arguments (not fields/locals/returns/elements).
- `[*]T` is an owned growable buffer with exactly one owner; no recursive types
  through `[*]`. It can appear in struct fields, array elements, enum payloads,
  and other `[*]T`, but not module variables/constants.

## Declarations

```phyx
const LIMIT: i32 = 100
var counter: u32 = 0

struct Point { x: f32, y: f32 }

enum Shape { Circle(f32), Rect(f32, f32), Empty }

pub const VERSION: i32 = 1
```

`let` is immutable, `var` is mutable; both require an initializer. Module-level
`var` is mutable global state; `pure fn` cannot touch it.

## Functions

```phyx
fn scale(mut p: Point, k: f32) {
  p.x *= k
  p.y *= k
}

pub pure fn area(s: Shape) f32 {
  match s {
    Shape.Circle(r) => return 3.14159 * r * r
    Shape.Rect(w, h) => return w * h
    Shape.Empty => return 0.0
  }
}

pub fn main() i32 {
  var p = Point{x: 1.0, y: 2.0}
  scale(mut p, 3.0)
  return 1
}
```

- Parameters are read-only by default. `mut` grants write access to the caller's
  variable, and the call site also writes `mut` (e.g. `scale(mut p, 2.0)`).
- A `pure fn` may not read/write module `var`, call `extern fn`, or call a
  non-pure function. `mut` parameters are allowed: only explicitly passed values
  are modified.
- Function values have type `fn(T) R`, may reference only top-level `pure fn`,
  and cannot capture locals.
- `extern fn name(...) ...` declares a host import and has no body.

## Statements and control flow

```phyx
if x > 0 { ... } else if x == 0 { ... } else { ... }
while x < 10 { x += 1 }
for i in 0..10 { ... }             // 0..9
for x in xs { ... }                // arrays, slices, [*]T
for c in "héllo" { ... }           // chars
match value {
  0 => ...
  1 | 2 => ...
  3..=9 => ...
  _ => ...
}
return expr         // or return
break
continue
```

- `if` and `match` are statements, not expressions. There is no `?:`.
- `match` arms may be blocks or single statements. Patterns support `_`,
  alternatives `a | b`, integer ranges `lo..=hi`, enum payload binding, and
  names. The compiler requires exhaustive coverage.
- `let`/`var` declarations appear as statements; use `var` when mutating.

## Operators

Five precedence levels (tightest first):

| Level | Operators |
| --- | --- |
| 5 | `*` `/` `%` `<<` `>>` `&` |
| 4 | `+` `-` `|` `^` |
| 3 | `==` `!=` `<` `<=` `>` `>=` (non-chaining) |
| 2 | `&&` |
| 1 | `||` |

Unary `-`/`!` bind tighter; postfix `.`, `[]`, and calls bind tightest.
Assignments: `= += -= *= /= %= &= |= ^= <<= >>=`. `x & 1 == 0` means
`(x & 1) == 0`; `1 < x < 3` is a compile error. `^` is bitwise XOR.

## Indexing, slicing, arrays

```phyx
let a = [10, 20, 30, 40]
let x = a[1]          // bounds checked
let s = a[1:3]        // slice view of elements 1,2
```

- `a[lo:hi]` is a view (hi exclusive); `len(xs)` is element count.
- Passing `[N]T` where `[]T` is expected passes the whole array as a slice.
- Indexing out of bounds traps at runtime; constant out-of-bounds is rejected.

## Dynamic arrays

```phyx
var v: [*]i32 = []
vec.push(mut v, 42)
let last = vec.pop(mut v)
let copy = vec.copy(v)
let moved = move v
```

See `memory-and-ownership.md` for ownership, release insertion, and `move`.

## Parameterized modules

A template file starts with `module Name(T: type, N: i32)` **without braces**;
the remainder of the file is the template body. Use it as
`use Ints = Stack(i32, 16)`; each use with arguments instantiates a fresh copy.
The file must be named after the template (`Stack.phx` for `Stack`). No
function-level generics or type inference exist for type parameters.

## Errors: `Result` and `try`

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

`try expr` requires a `Result` value and returns the same error type from the
enclosing function when it is `Err`. There are no exceptions.

## `par` tabulation

```phyx
let squares = par i in 0..8 { i * i }
```

Bounds must be compile-time constants; the body is checked as pure and cannot
use `vec.*` or call `mut`-parameter functions. Result type is `[hi-lo]T`, with
element `i` equal to the body at `i`. The current implementation is serial; the
result is specified to be order-independent.

## Tests

```phyx
test "adds" {
  assert(1 + 1 == 2)
  assert(2 + 2 == 4, "two plus two")
}
```

A test block becomes an exported parameterless function named `test <name>` in
the module. `assert` failure traps `unreachable`; an optional string message is
reported. Test blocks compile only in test mode (`phx test`).

## Deliberately unsupported constructs

No closures, tuples, method call syntax, `if`/`match` expressions, `?:`, `++`/`--`,
implicit numeric conversions, struct/string `==`, recursive data types through
`[*]`, garbage collection, manual `free`, exceptions, `null`, or pointer casts.
Use structs/enums, arrays with indices, explicit conversions, and `Result`.
