# Modules and standard library

## One file, one module

Each `.phx` file defines a module. Its name is the file's path relative to the
project root, without the `.phx` extension:

```text
project/
  Main.phx
  util/
    Math.phx
```

Here `util/Math.phx` defines the module `util/Math`. Modules in the same
directory may reference one another cyclically. Imports are always explicit:

```phyx
use Math = util/Math

pub fn main() i32 {
  return Math.twice(21)
}
```

Only `pub` items are visible from other modules. The `use` lines form the complete
dependency graph; `phx deps` reads only those lines. There are no implicit
imports and no package-level visibility.

## Parameterized modules

A parameterized module is a file whose first item is `module Name(params)`
without braces; the rest of the file is its body. Each `use` with arguments
instantiates a fresh copy of the template:

```phyx
// Stack.phx
module Stack(T: type, N: i32)

pub struct Box { data: [N]T, len: i32 }

pub fn make() Box { return Box{data: [0; N], len: 0} }
```

```phyx
use Ints = Stack(i32, 16)
use Floats = Stack(f32, 8)
```

Phyx has no function-level generics and does not infer type parameters. The
standard library's `Text`, `Result`, `IntMap`, and `StrMap` use this mechanism.

## Standard library

The toolchain ships the following modules in `lang/compiler/std/`:

| Module | Description |
| --- | --- |
| `Text` | owned UTF-8 text (`[*]u8`): concatenation, comparison, validation, integer parsing and formatting, splitting, and searching |
| `Result` | parameterized `Result(T, E)` and `try` |
| `IntMap`, `StrMap` | linear-probing hash maps with explicit capacity management and deterministic hashing |
| `Json` | flat token-array JSON parser with depth and token limits; helpers for fields and integers |
| `Bytes` | little- and big-endian integers, LEB128, and hexadecimal |
| `Blake2s`, `Sha256` | cryptographic hash functions |

`Float64.phx` and `Int64.phx` are additional library modules for `f64` and
64-bit integer operations; they are located in `lang/library/` and must be copied
to the project root.

Version 0.1.0 has no package manager and no automatic standard-library search
path. To use the standard library in a project, copy the `std/` directory into
the project root and import modules as `use Text = std/Text`. The compiler and
its test suite follow the same convention. A project manifest can pin the hash
of each dependency directory:

```json
{
  "deps": { "std": "blake2s:…" }
}
```

`phx lock` writes these hashes. Nothing is downloaded; a hash mismatch rejects
the build and reports both hashes.

## Tests in a project

```phyx
test "twice" {
  assert(2 * 2 == 4)
}
```

A test block compiles to an exported, parameterless function named `test twice`
in its module. `phx test` compiles and runs every block. The self-hosted `phx`
runs tests with its built-in interpreter by default; pass `--backend phyx` or
`--backend rv32` to select another backend.

## The self-hosting workspace

The compiler is a Phyx project in its own right. Its root contains `phx.json`
and `phx.files`; the latter lists the files needed under QEMU semihosting, where
directory listing is unavailable. Regenerate it with `phx files <dir>`.
