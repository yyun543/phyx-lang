# Phyx language specification

Status: **pre-1.0 working specification**. The self-hosted compiler in
`lang/compiler` is the reference implementation; this directory states the
rules it is expected to obey. Where the text and the compiler disagree, that is
a bug in one of them — please report it.

The normative files are:

| File | Subject |
| --- | --- |
| [lexical.md](lexical.md) | Source encoding, comments, tokens, literals, keywords |
| [grammar.md](grammar.md) | Grammar, statements, declarations, automatic separators |
| [types.md](types.md) | Type system, conversions, values, aggregates, views, vectors |
| [semantics.md](semantics.md) | Evaluation, purity, `par`, errors and traps |
| [memory.md](memory.md) | Value semantics, exclusivity, ownership, layout, stack and heap |
| [modules.md](modules.md) | Files, visibility, module parameters, standard library, tests |
| [abi.md](abi.md) | Wasm calling convention and data layout, host imports, target ABI basics |
| [toolchain.md](toolchain.md) | `phx` commands, project manifest, output targets, diagnostics |

The term **must** marks a requirement on conforming implementations. **may**
marks an implementation choice. The pre-1.0 language has no compatibility
promise between minor releases.

The conformance suite lives in `lang/tests` and is written in Phyx itself.
Every normative clause should have at least one test; the mapping is maintained
in `conformance.md` in this directory.

## Whole-language example

```phyx
const W: i32 = 320
var frames: u32 = 0

struct Vec3 { x: f32, y: f32, z: f32 }
enum Shape { Circle(f32), Rect(f32, f32), Empty }

pub pure fn area(s: Shape) f32 {
  match s {
    Shape.Circle(r) => return 3.14159 * r * r
    Shape.Rect(w, h) => return w * h
    Shape.Empty => return 0.0
  }
}

pub fn scale(mut v: Vec3, k: f32) {
  v.x *= k
  v.y *= k
  v.z *= k
}

pub pure fn sum(xs: []f32) f32 {
  var s = 0.0
  for x in xs { s = s + x }
  return s
}

pub fn main() i32 {
  var buf = [0.0; 64]
  var v = Vec3{x: 1.0, y: 2.0, z: 3.0}
  Main.scale(mut v, 2.0)
  let n = Main.sum(buf[0:8])
  return i32(n) + i32(frames) << 2
}
```

## Verification and conformance

- Positive tests live in `lang/tests/*.phx`; negative compile tests live in
  `lang/tests-reject/` (each has `Main.phx` and `expect.txt`).
- `conformance.md` maps normative clauses to tests and records backend coverage.
- `lang/formal/obligations.md` lists the invariants planned for machine-checked
  proof, their current test evidence, and their proof status. No proof is claimed
  in 0.1.0.
