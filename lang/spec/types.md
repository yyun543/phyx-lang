# Types and values

## Scalar types

| Type | Meaning |
| --- | --- |
| `i8`, `i16`, `i32`, `i64` | signed two's-complement integers, wrapping arithmetic |
| `u8`, `u16`, `u32`, `u64` | unsigned integers, wrapping arithmetic |
| `usize` | alias of `u32` |
| `int` | alias of `i32` |
| `bool` | `true`/`false` |
| `char` | one Unicode scalar value; compared and converted with `i32(c)`; no arithmetic |
| `f32` | IEEE 754 binary32 with one rounding mode (nearest, ties-to-even), subnormals preserved, one canonical NaN |
| `f64` | provided by the `Float64.phx` library module; operators expand to library calls |
| `i64`, `u64` | built in, with operators expanded to `Int64.phx` library functions |

`f32` has no exception flags or alternate rounding modes. `f64`, `i64`, and
`u64` literals and operations follow the same rules; `i64` decimal literals
must fit `[-2^63, 2^63)` and `u64` literals `[0, 2^64)`.

## Aggregates

- **Fixed-size arrays** `[N]T` are values: assignment copies all elements.
  `[N]T` literals are `[a, b, c]` or `[value; N]`.
- **Structs** are values, with fields in declaration order.
- **Enums** are values of a tagged union: one tag plus the payload of the
  active variant. Variants may be payload-less (a bare name) or carry one or
  more types. `match` must be exhaustive and may use `_`, `a | b`, and integer
  ranges `lo..=hi`.
- **Slices** `[]T` and **strings** `str` are `(address, length)` views. They may
  only be parameters (and arguments); they cannot be stored in locals, fields,
  returned, or put in arrays. `a[lo:hi]` creates a slice; passing an `[N]T`
  where `[]T` is expected passes the whole array. `len(xs)` is the length in
  elements for slices and arrays and in bytes for `str`.
- **Dynamic arrays** `[*]T` are owned, growable buffers. A `[*]T` has a single
  owner; it can be a local, a function parameter, a return value, a struct
  field, an array element, an enum payload, or an element of another `[*]T`.
  It cannot be a module variable or a constant, and there are no recursive
  types through `[*]`.

## Function types

`fn(A, B) R` is the type of a value that refers to a top-level `pure fn` with
the same signature. Function values cannot capture variables. Calling a
function value is always pure.

## Conversions

Conversions are explicit and written as calls: `i32(x)`, `u32(x)`, `u8(x)`,
`f32(x)`, and the other scalar names. Integer conversions truncate or extend
as two's complement. Floating-point to integer conversion saturates; NaN maps
to 0. `f32.bits(x)` / `f32.from_bits(u)` convert between `f32` and `u32` bit
patterns.

## Result and errors

There are no exceptions. `Result.phx` defines a generic module
`Result(T, E)`; `try expr` returns early from the enclosing function with the
same error. Errors are ordinary values.

## Truth and operators

`&&` and `||` short-circuit and require `bool` operands. `!` requires `bool`.
Comparisons yield `bool` and do not chain. Equality is defined for scalars,
and rejected for `str` and aggregates (compare contents explicitly). Integer
and float arithmetic require matching types.
