# Memory model

Phyx provides memory safety without a garbage collector, ownership annotations,
or lifetime parameters. Three design principles are responsible.

## Values are copied

Structs, enums, and fixed-size arrays have value semantics:

```phyx
var a = [1, 2, 3]
var b = a
b[0] = 9
// a[0] is still 1
```

Because assignment copies, a value can be cached or passed around without
coordination. Phyx has no pointer type and no `null` value.

## References are confined to a single call

A `mut` parameter borrows the caller's variable for the duration of the call.
A slice `[]T` or a string `str` is an `(address, length)` view. Neither can be
stored in a field or a local variable, returned from a function, or captured.

A reference therefore cannot outlive the call that created it, and the caller
always outlives the callee. Dangling references cannot occur, which is why
Phyx needs neither lifetimes nor a borrow checker.

## Exclusive access: one mutable path at a time

A single call may receive several arguments that refer to caller-owned memory.
The exclusive access rule requires that a `mut` argument must not alias any
other argument passed by address. The same data is never exposed to two
writers at the same time.

Overlap is determined by the access path:

- `v.x` and `v.y` do not overlap;
- `a[0]` and `a[1]` do not overlap;
- `a[i]` and `a[j]` are assumed to overlap.

Read-only scalar arguments are copied before the call and take no part in the
check, so `scale(mut v, v.x)` is valid. When a module variable is passed by
address, the compiler inspects the call graph and rejects any callee that
accesses that variable by name while the address is live.

## Owned dynamic arrays: `[*]T`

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

## Stack and heap

- The stack is fixed at compile time (64 KiB by default). A frame larger than
  the entire stack region is rejected at compile time; stack overflow at run
  time raises a trap.
- The heap is reserved for `[*]T`. It grows on demand up to `maxPages` (256
  pages of 64 KiB, or 16 MiB, by default). Exceeding the limit raises a trap.
- A diagnostic for an oversized frame reports both sizes and suggests reducing
  the arrays, allocating a `[*]T` on the heap, or increasing `stackBytes`.

## Guarantees

Phyx programs cannot exhibit out-of-bounds access, dangling references,
uninitialized values, null pointers, use-after-free, double free, or type
confusion. There are no GC pauses, no manual `free`, no borrow checker, and no
lifetime syntax. The compiler and runtime form the trusted computing base; the
security policy describes the boundary of these guarantees.
