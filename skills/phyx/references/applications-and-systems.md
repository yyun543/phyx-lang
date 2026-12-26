# Building systems and applications in Phyx

## Project setup

```text
myapp/
  Main.phx
  util/
    Math.phx
  std/              # copied from lang/compiler/std/ when std is used
  Int64.phx         # optional, only if i64/u64/f64 is used
  Float64.phx       # optional
  phx.json          # optional: entry, stackBytes, maxPages, deps, note
  phx.files         # only needed when the target cannot list directories
```

- Modules are files; `use Math = util/Math`; the `use` lines are the dependency
  graph.
- `phx.json` example: `{"entry": "Main.main", "stackBytes": 262144,
  "maxPages": 512}`.
- Do not add a package manager or hidden search paths. Vendoring `std/` and
  explicit `use` is the model. Dependency directories can be hash-locked in
  `phx.json` (`deps`) and rewritten with `phx lock`.

## Core design patterns

### Pure computation first

Keep parsing, calculation, scheduling, layout, and state transitions in
`pure fn` taking explicit inputs. Keep I/O, clocks, randomness, and capability
calls in small wrappers at the edge. This makes tests deterministic and lets
the compiler enforce what can be shared.

```phyx
pub pure fn clamp(x: i32, lo: i32, hi: i32) i32 {
  if x < lo { return lo }
  if x > hi { return hi }
  return x
}
```

### Public functions mutate through `mut`

For stateful structures, pass `mut Struct` and return results/errors. Do not
stash large buffers in module `var`s; module vars are global mutable state and
are forbidden to `pure fn`.

```phyx
pub fn pushItem(mut items: Items, value: i32) {
  ...
}
```

### Errors as values

Use `Result(T, E)` and `try` for fallible operations. Reserve traps for broken
invariants/bounds; return explicit errors for user/input failures.

```phyx
use Text = std/Text
use Num = std/Result(i32, i32)

fn parseCount(s: []u8) Num.R {
  let p = Text.parseInt(s)
  if !p.ok { return Num.R.Err(1) }
  return Num.R.Ok(p.value)
}
```

### Views at the boundary, copies inside

Functions that only read arrays/slices/strings take `[]T`/`str`. To retain data
beyond the call, copy into `[N]T` or an owned `[*]T`. Never return a view.

```phyx
pub pure fn sum(xs: []i32) i32 {
  var total = 0
  for x in xs { total += x }
  return total
}
```

### Growable buffers

Use `[*]T` with `vec.push`, `vec.pop`, `vec.copy`, `move`. Explicitly copy when
two live values are needed. Use `for i in 0..len(v)` when indices are needed;
avoid retaining slices across pushes.

### Trees and graphs

Phyx has no recursive data types. Store nodes in a flat array/`[*]Node` and
refer by integer index; validate indices through bounds checks and explicit
`Result`/traps. This is the preferred parser, AST, heap, and graph representation.

### Deterministic concurrency

`par i in lo..hi { expr }` expresses an index-parallel array transform. Its body
is pure, bounds are compile-time constants, and the result is independent of
evaluation order. The current runtime is serial; do not benchmark it as parallel.
For worker-style concurrency, use explicit `Host.start/wait/take` capability
calls at the host boundary (not available in the pure playground).

## Host boundary and capabilities

`Host.phx` (copy `lang/compiler/Host.phx` to the project root) declares:

`recv`, `send`, `now`, `random`, `log`, `peek`, `start`, `wait`, `take`.

- Host calls are imports; `phx run`/`phx test` don't supply them. A real host
  adapter must provide them.
- `start(cap, req)` is a capability request; the host decides whether the
  capability is granted. `wait`/`take` implement scoped, batched async at the
  host boundary — no language async.
- Keep all non-determinism behind these calls so pure functions and tests remain
  reproducible.

## Targets and resource limits

- WebAssembly module: portable default for hosts and browser playground.
- Native images: `x86_64-macos`, `aarch64-macos`, `x86_64-linux`,
  `aarch64-linux`, plus bare-metal `rv32`/`aarch64`/`rv64`/`x86_64`.
- Bare metal/semihosting: no directory listing; ship `phx.files`; no directory
  creation; no spaces in semantic arguments; fixed guest RAM (`--ram`).
- `maxPages` limits heap; stack is fixed at compile time; recursion depth is
  bounded by the stack. Avoid unbounded recursion in input-driven code; prefer
  explicit stacks (as the JSON library does).
- macOS binaries are ad-hoc signed; not notarized. Plan distribution accordingly.

## Performance workflow

1. Measure with `phx prof <project> --entry ...` (RV32 instruction counts per
   function/line) or `phx build` + target profiling.
2. Optimize algorithmic/memory first: copy patterns, bounds checks, allocation
   churn (`vec.push` growth), and avoided work.
3. Compare backends when relevant; do not infer engine/native speed from one
   backend.
4. Keep determinism: do not replace fixed reduction order with order-dependent
   reductions; `par` is for index-independent transforms.

## Suggested architecture for larger applications

- `core/` pure domain modules (types + pure functions + tests).
- `runtime/` owned state/buffers, mutating functions, error handling.
- `host/` thin host adapters around `Host`/`Sys` capabilities.
- `main` parses arguments, runs the pure core, writes results through host.
- Tests live beside modules as `test "..."` blocks; deterministic cases cover
  boundaries and failure paths.
- Follow `lang/compiler/` for a large Phyx codebase: pools+indices, explicit
  `Result`, layering, and self-tests.

## Things to avoid

- Global mutable state; storing views; returning slices; `let b = a` on `[*]T`;
  overlapping `mut` arguments; recursive types; unbounded recursion on untrusted
  input; implicit numeric mixing; assuming `par` is parallel; assuming JS/Node
  or engine backend exists.
