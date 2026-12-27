# Getting started

Phyx ships as native, self-hosted binaries for macOS and Linux on x86-64 and
arm64. This page takes you from installation to a checked, tested program. For
the system view behind these commands, see [Architecture diagrams](architecture.md)
and [Figure 01](architecture.md).

## Install

1. Download the archive for your platform from the
   [downloads page](https://phyx-lang.com/downloads/):
   `phyx-aarch64-macos.tar.gz`, `phyx-x86_64-macos.tar.gz`,
   `phyx-aarch64-linux.tar.gz`, or `phyx-x86_64-linux.tar.gz`.
2. Verify its SHA-256 checksum against `SHA256SUMS`.
3. Unpack the archive and place `phx` on your `PATH`.

```sh
tar xzf phyx-aarch64-macos.tar.gz
install -m 755 phx ~/.local/bin/phx
phx --help
```

Alternatively, the installer performs the download, checksum verification, and
installation in one step:

```sh
curl -fsSL https://phyx-lang.com/install.sh | sh
```

The VS Code extension, which provides syntax highlighting for `.phx` files, is
distributed separately as a `.vsix` file on the same downloads page.

## Hello, Phyx

A Phyx project is a directory of `.phx` files. Create `Main.phx`:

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

Then run:

```sh
phx check .
phx run . --entry Main.main
phx test .
```

The program returns `1160`: `checksum` sums the Unicode scalar values of
`"hello, world"` and is marked `pure fn`, so the compiler verifies that the
result depends only on its input. Phyx has no implicit I/O; interacting with
the outside world uses an explicit host-boundary call. `phx test` runs the
included test block and reports `1 passed, 0 failed`.

## A first working program

```phyx
pub pure fn sum(xs: []i32) i32 {
  var s = 0
  for x in xs { s += x }
  return s
}

pub fn main() i32 {
  let a = [1, 2, 3, 4]
  return sum(a[1:3])
}
```

`sum` takes a slice view `[]i32`; `a[1:3]` is a view of elements 1 and 2.
`pure fn` tells the compiler to verify that the function depends only on its
inputs.

Tests can live in the same file or in another `.phx` file:

```phyx
test "sum of a slice" {
  let a = [1, 2, 3, 4]
  assert(sum(a[1:3]) == 5)
}
```

A failed `assert` raises a `trap`. `assert(cond, "message")` attaches a message
to the failure report.

## Compiling for a target

```sh
phx build . -o app.wasm                                    # Wasm module
phx build . --target x86_64-macos --entry Main.main -o app
phx build . --target rv32 --entry Main.main --ram 16 -o app.bin
```

See [Targets and self-hosting](targets.md) for the full target list, image
containers, and how to run bare-metal images.

## Project manifest

An optional `phx.json` in the project root sets the default entry point, stack
size, and heap limit:

```json
{
  "entry": "Main.main",
  "stackBytes": 65536,
  "maxPages": 256
}
```

With `entry` configured, `phx run .` no longer needs `--entry`.

## Where to go next

- [Language tour](language-tour.md) — types, control flow, and pattern matching
- [Memory model](memory-model.md) — value semantics, `move`, and `[*]T`
- [Modules and standard library](modules-and-stdlib.md) — projects and reusable code
- [Toolchain](toolchain.md) — commands, backends, and diagnostics
- [Architecture diagrams](architecture.md) — all 14 diagrams
