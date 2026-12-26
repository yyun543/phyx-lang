# Memory and ownership

Canonical guide: `lang/docs/en/memory-model.md`; normative rules:
`lang/spec/memory.md` and `lang/spec/semantics.md`.

Phyx guarantees memory safety without GC, ownership annotations, or lifetimes.
Three principles implement it.

## Values copy

```phyx
var a = [1, 2, 3]
var b = a
b[0] = 9
// a[0] is still 1
```

Structs, enums, and `[N]T` copy on assignment and on non-`mut` parameter passing.
Scalars copy by value. There are no pointers and no `null`.

## References are confined to one call

A `mut` parameter borrows the caller's variable for one call. `[]T` and `str`
are `(address, length)` views. None may be stored in a local, a field, returned,
or captured. Because a reference ends with the call and the caller outlives the
callee, dangling references cannot occur, so no lifetimes or borrow checker are
needed.

## Exclusive access: one mutable path at a time

The same data must never be exposed to two writers in one call. A `mut` argument
must not alias or overlap any other argument passed by address (aggregates,
slices, `mut` scalars). Overlap is based on access paths:

```phyx
struct Pair { a: i32, b: i32 }
fn bump(mut x: i32, mut y: i32) { x += 1; y += 1 }

var p = Pair{a: 1, b: 2}
bump(mut p.a, mut p.b)   // ok
// bump(mut p.a, mut p.a) // rejected: exclusive access
```

- `v.x` and `v.y` do not overlap; `a[0]` and `a[1]` do not overlap;
  `a[i]` and `a[j]` are treated as possibly overlapping.
- Read-only scalar arguments are copied before the call and do not participate;
  `scale(mut v, v.x)` is valid.
- If a module variable is passed by address, the compiler checks the call graph:
  the callee (and its callees) may not access that variable by name while the
  address is live.

This check is entirely compile-time. Diagnostics include the words
`exclusive access` and name the conflicting arguments; fix by passing disjoint
paths, copying a scalar, or restructuring to one mutable path.

## Owned dynamic arrays

```phyx
var v: [*]i32 = []
vec.push(mut v, 42)
let x = vec.pop(mut v)
let w = vec.copy(v)
```

- A `[*]T` owns its buffer; `let b = a` is rejected (`not copied implicitly`).
  Use `vec.copy(a)` for an explicit deep copy or `move a` to transfer ownership.
- After `let b = move a`, `a` is unusable (`was moved`). Reassign it before use.
- Sources for a `let`, assignment, or `return` of `[*]T` are a call,
  `vec.copy(...)`, `[]`, or `move x`.
- The compiler inserts release at variable overwrite and function exit;
  `return v` transfers ownership to the caller. No user `free`.
- `vec.push` may reallocate; no stored reference can observe the move.
- `vec.pop` on an empty array traps.
- `[*]T` may be a struct field, array element, enum payload, or element of
  another `[*]T`. It cannot be a module variable/constant. Recursive types through
  `[*]` are rejected; represent trees as arrays of nodes with integer indices.

## Stack and heap

- Stack is fixed at compile time, default 64 KiB (`stackBytes`). Frames larger
  than the whole stack are rejected at compile time; overflow traps at runtime.
- Heap is only for `[*]T`; grows with `memory.grow` to `maxPages`
  (default 256 pages = 16 MiB). Exhaustion traps `unreachable`.
- A too-large frame diagnostic reports both sizes and suggests smaller arrays,
  a heap `[*]T`, or raising `stackBytes`.

## Layout and ABI facts (for compiler work)

- 4-byte alignment for scalars/aggregates (except `u8` arrays); struct fields in
  declaration order; enum = 4-byte tag + largest payload.
- `[*]T` header: 12 bytes (buffer address, element count, capacity class).
- Wasm memory: modules, constants, strings, then stack downward (global 0),
  then heap upward. See `lang/spec/abi.md` for the normative layout.

## Safe design idioms

- Prefer `[N]T` when capacity is known; use `[*]T` only for growable data.
- Keep large state in locals passed as `mut` parameters, so ownership and
  mutation are visible in signatures.
- Do not return views; return owned `[*]T` or write into an output parameter.
- For parser/AST-like data, store nodes in arrays and refer by index instead of
  recursive pointers.
- Avoid hidden globals; `pure fn` makes dependence explicit and testable.
- For buffer growth, return the new buffer or use `vec.push`; never keep an old
  slice/address across a growth operation.
