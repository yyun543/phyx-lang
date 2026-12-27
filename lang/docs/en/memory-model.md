# Memory model

Phyx provides memory safety without a garbage collector, lifetime parameters, or
a borrow checker. The model has three rules:

1. **Values are copied** on assignment and on non-`mut` argument passing.
2. **References are call-scoped**: a `mut` parameter, `[]T`, or `str` cannot be
   stored, returned, or captured.
3. **`[*]T` has one owner**: ownership moves explicitly, is copied with
   `vec.copy`, and is released by the compiler.

Exclusive access and purity are checked at the call site and in the function
body. The figures below summarize those checks and the byte-level runtime
layout.

## Ownership and access at a glance

![State machine and decision tables for ownership, exclusive access, and pure functions](../assets/diagrams/05-checker-ownership-exclusive-access-and-pure-functions.en.svg)

*Figure 05. `[*]T` ownership moves between `Owned` and `Moved`, returns to
`Owned` by reassignment, and is released at overwrite or scope exit. The decision
tables show the exclusive-access and pure-function rules.*

The rest of this page expands these rules. The relevant compiler implementation
is in `sema/Flow.phx`, `sema/CheckCall.phx`, `sema/CheckStmt.phx`, and
`sema/State.phx`.

## Values are copied

Structs, enums, and fixed-size arrays have value semantics:

```phyx
var a = [1, 2, 3]
var b = a
b[0] = 9
// a[0] is still 1
```

Assignment copies; non-`mut` parameters copy; a result or temporary is a value.
Values can therefore be cached, stored, and passed without coordination. Phyx
has no pointer type and no `null` value.

## References are call-scoped

A `mut` parameter borrows the caller's variable for the duration of the call; a
slice `[]T` or string `str` is an `(address, length)` view. None of them can be
stored in a field or local variable, returned, or captured by a function value.

A reference therefore cannot outlive the call that created it, and the caller
always outlives the callee. Dangling references cannot occur, so Phyx needs
neither lifetimes nor a borrow checker.

## Exclusive access

A call can receive several arguments that point into caller-owned memory. The
exclusive-access rule requires that a `mut` argument must not alias another
argument passed by address. The same data is never exposed to two writers at the
same time.

Overlap is decided by the access path:

- `v.x` and `v.y` do not overlap;
- `a[0]` and `a[1]` do not overlap;
- `a[i]` and `a[j]` are assumed to overlap (`STEP_ANY`).

Read-only scalar arguments are copied before the call and do not participate in
the check, so `scale(mut v, v.x)` is valid. When a module variable is passed by
address, the compiler inspects the call graph and rejects a callee that accesses
that variable by name while the address is live.

## Ownership of `[*]T`

```phyx
var v: [*]i32 = []
vec.push(mut v, 42)
let x = vec.pop(mut v)
let w = vec.copy(v)
```

A `[*]T` owns its buffer. Assigning one `[*]T` to another with `let b = a` is
rejected, because it would create two owners. Ownership can be transferred
explicitly:

```phyx
var a: [*]i32 = []
vec.push(mut a, 1)
let b = move a
// a is no longer usable here
```

The compiler inserts a release when a variable is overwritten and at function
exit. `return v` transfers ownership to the caller. `vec.push` may reallocate
the buffer, but no stored reference can observe the move.

A `[*]T` may be a struct field, an array element, an enum payload, or an element
of another `[*]T`. It cannot be a module variable or a constant, and recursive
types through `[*]` are rejected. Represent trees as an array of nodes with
integer indices: the indices are bounds-checked, so an incorrect index is a
logic error rather than a memory-safety violation.

For a `let`, assignment, or `return` of a `[*]T`, the right-hand side must be a
call, `vec.copy(...)`, `[]`, or `move x`.

## IR, memory layout, and ABI

![Byte-level memory layout and ABI word layout](../assets/diagrams/06-ir-memory-layout-and-abi.en.svg)

*Figure 06. Linear-memory regions, type layout in byte cells, and the Wasm ABI
word layout for a call. The full region boundaries are: `[0, 8)` unused;
`[8, strBase)` data; `[strBase, dataEnd)` strings; `[dataEnd, stackTop)` stack;
`[stackTop, stackTop + 128)` 32 free-list heads; heap buffers from
`stackTop + 128`.*

In a stack frame, a `[*]T` value is a 12-byte header: buffer address, count, and
size class. The buffer itself is in the heap. A `[]T` or `str` value is two
words: address and length. A struct or fixed array is laid out in field/element
order with 4-byte alignment. The ABI passes scalars by value, aggregates and
`mut` scalars by address, slices and strings as two words, and an aggregate
return through a hidden result pointer.

## Stack and heap

- The stack is fixed at compile time (64 KiB by default). A frame larger than
  the entire stack region is rejected at compile time; stack overflow at run
  time raises a `trap`.
- The heap is reserved for `[*]T`. It grows on demand up to `maxPages` (256 pages
  of 64 KiB, or 16 MiB, by default). Exceeding the limit raises a `trap`.
- A diagnostic for an oversized frame reports both sizes and suggests reducing
  the arrays, allocating a `[*]T` on the heap, or increasing `stackBytes`.

## Guarantees

Phyx programs cannot exhibit out-of-bounds access, dangling references,
uninitialized values, null pointers, use-after-free, double free, or type
confusion. There are no GC pauses, no manual `free`, no borrow checker, and no
lifetime syntax. The compiler and runtime form the trusted computing base; the
security policy describes the boundary of these guarantees.

## Read next

- [Compiler internals](compiler-internals.md) — how `Flow`, `CheckCall`, and
  `State` implement these checks.
- [Targets and self-hosting](targets.md) — how stack and heap are placed in
  image containers.
- [Verification and testing](verification.md) — the obligations and tests for
  these rules.
