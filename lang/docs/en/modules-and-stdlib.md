# Modules and standard library

A Phyx program is a directory of modules, not a package graph managed by an
external tool. This page covers how files become modules, how parameterized
modules work, which modules are shipped in `std/`, and how the compiler's own
workspace is organized.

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
directory may reference one another cyclically by their short module name.
Imports from other directories are explicit:

```phyx
use Math = util/Math

pub fn main() i32 {
  return Math.twice(21)
}
```

Only `pub` items are visible from other modules. The module dependency graph is
formed by `use` edges plus same-directory references; `phx deps` reports that
graph. There is no package-level visibility.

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

Phyx has no function-level generics and does not infer type parameters.
`Result`, `IntMap`, and `StrMap` in the standard library use this mechanism.

## Standard library

The toolchain ships the following modules in `lang/compiler/std/`:

| Module | Responsibility |
| --- | --- |
| `Text` | owned UTF-8 text (`[*]u8`): concatenation, comparison, validation, integer parsing and formatting, splitting, and searching |
| `Result` | parameterized `Result(T, E)` and `try` |
| `IntMap`, `StrMap` | linear-probing hash maps with explicit capacity management and deterministic hashing |
| `Json` | flat token-array JSON parser with depth and token limits; helpers for fields and integers |
| `Bytes` | little- and big-endian integers, LEB128, and hexadecimal |
| `Blake2s`, `Sha256` | cryptographic hash functions |

`Bytes` and `Json` build on `Text`; the remaining `std/` modules are
self-contained. The dependency view and API summaries are in Figure 12.

![UML component dependency diagram of the standard library and optional root modules](../assets/diagrams/12-standard-library-and-optional-libraries.en.svg)

*Figure 12. The `std/` modules and their actual dependencies, plus the optional
`Int64.phx` and `Float64.phx` root modules.*

`Float64.phx` and `Int64.phx` add `f64` and 64-bit integer operations. They are
root modules: copy them to the project root and keep their file names. The
compiler expands `i64`, `u64`, and `f64` operators into calls to these modules.

Version 0.1.0 has no package manager and no automatic standard-library search
path. To use the standard library in a project, copy the modules you need (in
the `std/` directory) into the project root and import them as
`use Text = std/Text`. The compiler and its test suite follow the same
convention. A project manifest can pin the hash of each dependency directory:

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

## Read next

- [Toolchain](toolchain.md) — commands, the host boundary, and project
  manifests.
- [Architecture diagrams](architecture.md) — compiler and runtime structure.
- `lang/spec/modules.md` — normative module rules.
