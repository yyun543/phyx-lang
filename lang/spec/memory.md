# Memory model

## Value semantics

Every assignment, argument pass of a non-`mut` parameter, and return of an
aggregate is a copy unless the parameter is passed by address. `let b = a` for
an aggregate copies `a`. Scalars are passed by value.

## Second-class references

There are no pointer types and no reference type that can be stored. The only
references are:

- a `mut` parameter, which aliases the caller's location for the duration of
  one call;
- a slice `[]T` or `str`, which is `(address, length)` and may only be a
  parameter or argument.

Because a reference cannot outlive the call, there are no dangling
references, no lifetime annotations, and no need for a garbage collector.

## Exclusive access

The exclusive access rule forbids exposing the same data to two writers at
once. In one call, a `mut` argument's location must not alias or overlap any
other argument passed by address (aggregates, slices, `mut` scalars). Overlap
is decided by
access path: `v.x` and `v.y` do not overlap; `a[0]` and `a[1]` do not overlap;
`a[i]` and `a[j]` are assumed possibly overlapping. Read-only scalar arguments
are copied before the call and do not take part.

A module variable passed by address is checked across the call graph as
described in [semantics.md](semantics.md).

## Dynamic arrays `[*]T`

`[*]T` is an owned growable buffer with a single owner. The source of a
`let`, assignment, or `return` of `[*]T` must be a call, `vec.copy(...)`, `[]`,
or `move x`. Copying with `let b = a` is rejected because it would create two
owners. The compiler inserts release at variable overwrite and function exit;
`return v` transfers ownership to the caller. `vec.push` may reallocate; no
stored reference can observe the move.

`vec.copy(v)` makes an explicit deep copy; `vec.push(mut v, x)` appends;
`vec.pop(mut v)` returns and removes the last element (traps when empty).

## Stack and heap

- The stack region is fixed at compile time (default 64 KiB), grows downward,
  and is checked at function entry and prologue. A frame larger than the entire
  stack region is rejected at compile time; runtime overflow is a trap.
- The heap exists only for `[*]T`. It starts after the stack region and grows
  upward on demand up to `maxPages` (default 256 pages of 64 KiB = 16 MiB).
  Exceeding the limit traps.

## Data layout (Wasm target)

| Region | Contents |
| --- | --- |
| `[0, 8)` | Unused; 0 is never a valid address |
| `[8, strBase)` | Module variables and aggregate constants |
| `[strBase, dataEnd)` | String literals |
| `[dataEnd, stackTop)` | Stack, growing downward; stack pointer is Wasm global 0 |
| `[stackTop, …)` | Heap, growing upward; grows with `memory.grow` |

Struct fields are laid out in declaration order with 4-byte alignment (except
`u8` arrays). An enum is a 4-byte tag followed by the largest variant payload.
A `[*]T` header is 12 bytes: buffer address, element count, capacity class.
The exact layout is part of the ABI in [abi.md](abi.md).
