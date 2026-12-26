# Standard library and optional libraries

Sources: `lang/compiler/std/*.phx` (toolchain standard library). There is no
package manager. Copy the modules you need into the project as `std/` and import
them with `use Text = std/Text`. The compiler and `lang/tests` copy the tree the
same way; `scripts/sync-std.sh` keeps `lang/tests/std` in sync.

For a project:

```sh
cp -R <repo>/lang/compiler/std <project>/std
```

Optional libraries `Int64.phx` and `Float64.phx` live in `lang/library/`. The
compiler expects them at the **project root** with those exact names:

```sh
cp <repo>/lang/library/Int64.phx <repo>/lang/library/Float64.phx <project>/
```

## Text

```phyx
use Text = std/Text
```

- `Text.Parsed{ok: bool, value: i32}`
- `append(mut dst: [*]u8, src: []u8)` — append bytes.
- `concat(a: []u8, b: []u8) [*]u8` — new owned buffer.
- `eq(a: []u8, b: []u8) bool`, `startsWith(prefix)`, `find(needle) i32`.
- `split(s: []u8, sep: u8) [*][*]u8` — owned list of owned buffers.
- `parseInt(s: []u8) Parsed`, `fromInt(n: i32) [*]u8`.
- `valid(s: []u8) bool` — UTF-8 validation.

`str` arguments convert where a view is expected; an owned `[*]u8` can be
passed as a `[]u8` view. `vec.copy("abc")` creates owned text.

## Result

`std/Result.phx` is a parameterized module:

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

`try` returns the same error type from the current function. `T` and `E` may
differ between caller and callee (`Ok` type can change).

## IntMap and StrMap

```phyx
use IntMap = std/IntMap(i32)
use StrMap = std/StrMap(i32)

var m = IntMap.new(-1)          // missing value = -1
IntMap.put(mut m, 42, 7)
let f = IntMap.get(mut m, 42)   // Found{ok, value}
IntMap.remove(mut m, 42)

var names = StrMap.new(-1, 0)   // missing value, hash seed
StrMap.put(mut names, "alice", 3)
assert(StrMap.has(mut names, "alice"))
assert(StrMap.get(mut names, "alice").value == 3)
```

Both are linear-probing tables; reads take `mut m` because the map owns
buffers. Values must be copyable. Iterate by index with `size`, `slotCount`,
`isLive`, `keyAt`, `valueAt`. Hashes are deterministic; untrusted inputs should
use a random seed (via the host).

## Json

```phyx
let src = vec.copy("{\"a\": 1}")
let doc = Json.parse(src[0:len(src)], 8, 100)
if doc.err != 0 { ... } // see ERR_* and doc.pos
let v = Json.field(src[0:len(src)], doc.toks, 0, "a")
let n = Json.int(src[0:len(src)], doc.toks, v) // Text.Parsed
```

- Constants: `NULL FALSE TRUE NUMBER STRING ARRAY OBJECT`, error codes
  `ERR_SYNTAX ERR_DEPTH ERR_TOKENS ERR_TRAILING ERR_UTF8`.
- `Doc{err, pos, toks: [*]Tok}`; `Tok{kind,start,end,size,next}` references a
  byte range in the source without copying.
- Functions: `parse(src, maxDepth, maxToks)`, `item(toks, arr, k)`,
  `field(src, toks, obj, key)`, `is(src, toks, i, text)`,
  `int(src, toks, i) Text.Parsed`, `unescape(src, toks, i) [*]u8`,
  `quote(mut out, s)`, `canon(src, toks) [*]u8`.
- The parser uses an explicit stack, enforces depth/token limits, and never
  recurses on input, so malicious nesting becomes an error, not stack failure.
- Numbers are kept as source text; strings retain escapes until `unescape`.

## Bytes

```phyx
var out: [*]u8 = []
Bytes.put32(mut out, 0x01020304) // appends little-endian
Bytes.put32be(mut out, 0x01020304)
var p = 0
let w = Bytes.read32(out[0:len(out)], mut p)
let h = Bytes.hex(255)           // "ff"
```

Functions: `read32`, `put32`, `put16`, `put64`, `put64x`, `put32be`, `put64be`,
`uleb`, `sleb`, `hex`, `hex0x`. `put*` append to an owned `[*]u8`.

## Hashes

- `Blake2s`: `hash(data: []u8) [32]u8`; incremental `init(outlen)`/
  `initKeyed(outlen, key)` + `update(mut s, data)` + `final(mut s)`; RFC 7693.
- `Sha256`: `hash(data: []u8, from: i32, to: i32) [32]u8`.
- Tests cover published reference vectors; keep byte-for-byte behavior.

## Optional Int64 and Float64 libraries

Copy `Int64.phx` and `Float64.phx` from `lang/library/` to the project root.
The compiler expands `i64`/`u64`/`f64` operators and conversions into calls to
these modules. They use only `u32` words and work on every backend. Without the
library, the diagnostic says which file is required.

```phyx
let a: i64 = 5
let b: i64 = 7
let x: f64 = 1.5
let y: f64 = 2.0
return i32(a * b) + i32(x + y) // 38
```

## Host interface

`lang/compiler/Host.phx` defines the program-facing host imports (`recv`, `send`,
`now`, `random`, `log`, `peek`, `start`, `wait`, `take`). Copy `Host.phx` into a
project root when needed and import `use Host = Host`. Host imports are not
available in `phx run`, `phx test`, or the web playground; they require a host
adapter. `Host` is the only declared boundary for non-determinism; pure code
should not depend on it.

## Missing or not shipped

No package manager, no automatic std search path, no formatter library. Copying
files is intentional. Do not add JS/npm dependencies to solve a library gap.
