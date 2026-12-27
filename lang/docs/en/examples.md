# Examples

These programs live in `lang/examples/` and are run by the test script. They
illustrate the rules that [Memory model](memory-model.md) and
[Compiler internals](compiler-internals.md) describe; for the visual map, see
[Architecture diagrams](architecture.md).

## What each example shows

| Example | Concepts |
| --- | --- |
| Hello | `pure fn`, tests, a runnable program |
| Values, slices, and owned arrays | value copies, slice views, `[*]T`, compiler-inserted release |
| Matching an enum | enum payloads and exhaustive `match` |
| More programs | conformance tests and the compiler source |

## Hello

```phyx
// hello, world: the same value on every backend.
pub pure fn checksum(s: str) i32 {
  var sum = 0
  for c in s { sum += i32(c) }
  return sum
}

pub fn main() i32 {
  return checksum("hello, world")
}

test "hello, world" {
  assert(checksum("hello, world") == 1160)
}
```

Run it:

```sh
phx run lang/examples/hello
phx test lang/examples/hello
```

## Values, slices, and owned arrays

```phyx
pub pure fn sum(xs: []i32) i32 {
  var s = 0
  for x in xs { s += x }
  return s
}

pub fn main() i32 {
  var v: [*]i32 = []
  for i in 1..6 { vec.push(mut v, i) }
  return sum(v) * 2
}

test "dynamic array sum" {
  var v: [*]i32 = []
  for i in 1..6 { vec.push(mut v, i) }
  assert(sum(v) == 15)
}
```

`s` is copied. A slice such as `a[1:4]` is a view. A `[*]i32` owns its buffer,
and the compiler inserts the release.

## Matching an enum

```phyx
enum Shape { Circle(i32), Rect(i32, i32), Empty }

pure fn area(s: Shape) i32 {
  match s {
    Shape.Circle(r) => return r * r
    Shape.Rect(w, h) => return w * h
    Shape.Empty => return 0
  }
}

pub fn main() i32 {
  return area(Shape.Rect(3, 4))
}
```

## More programs

The conformance tests under `lang/tests/` are complete small programs as well.
The compiler, the standard library modules, and every backend in
`lang/compiler/` are also written in Phyx and make useful reading.

## Read next

- [Language tour](language-tour.md) — the rules behind these programs.
- [Memory model](memory-model.md) — ownership and layout.
- [Verification and testing](verification.md) — how examples are checked.
