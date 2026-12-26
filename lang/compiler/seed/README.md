# Bootstrap seed

`phx.bin` is a flat RV32 image of the whole Phyx toolchain (compiler,
formatter, interpreter, translators, emulator) built with
`phx build --target rv32 --entry cli/Phx.main --ram 160`. It is loaded at
`0x80000000`. All host calls are RISC-V semihosting (provided by QEMU), so
building and running Phyx requires only QEMU.

The image is a trust anchor: like Go and Rust, the first executable has to come
from somewhere. It is built from this same source tree, and the whole toolchain
can be rebuilt by it.

## Usage

Project directories passed to the seed need a `phx.files` manifest, because
semihosting cannot list directories. Generate it with `phx files` on a host
that can list directories.

```sh
# Compile a project (run from the repository root).
qemu-system-riscv32 -M virt -m 1024M -display none -serial none -monitor none -bios none \
  -device loader,file=lang/compiler/seed/phx.bin,addr=0x80000000,cpu-num=0 \
  -semihosting-config enable=on,target=native,arg=build,arg=lang/compiler,arg=-o,arg=/tmp/phyxc.wasm

# Build an RV32 image from a project.
qemu-system-riscv32 -M virt -m 1024M -display none -serial none -monitor none -bios none \
  -device loader,file=lang/compiler/seed/phx.bin,addr=0x80000000,cpu-num=0 \
  -semihosting-config enable=on,target=native,arg=build,arg=PROJECT,arg=--target,arg=rv32,arg=--entry,arg=Main.main,arg=--ram,arg=16,arg=-o,arg=/tmp/app.bin
```

The command line is a list of words separated by spaces (an argument cannot
contain a space); the process exit code is the `phx` exit code (0 success, 1 the
code has a problem, 2 wrong usage).

Most users do not need QEMU: `scripts/build-phx.sh <target>` wraps the build
command and writes a native `phx`.

## Trust and reproduction

- The seed is the bootstrap trust anchor and a build artifact of this source
  tree. The self-hosted toolchain rebuilds it byte-for-byte, so no second
  implementation is required.
- Reproduction: `scripts/check-selfhost.sh <host-target>` builds a native `phx`
  from the seed, lets it compile the compiler, and checks that the next
  generation is byte-identical.
- **Changing the host interface (`sys/Sys` extern function names or count)
  requires rebuilding two generations.** An old seed does not know a new import
  name and fills it with `ebreak`, so the image built by the old seed has a
  broken import. The procedure: old seed builds generation 1, generation 1
  builds generation 2, generation 2 rebuilds itself to confirm the fixed point;
  **commit generation 2**.
- The seed may lag behind the sources. After a source change the old seed still
  produces a correct `phyxc.wasm`, but the bytes will not equal a freshly built
  image. Rebuild with an existing native `phx`:

  ```sh
  PHX=out/phx-x86_64-macos scripts/build-seed.sh
  ```

  Then update the hash below.

SHA-256 of `phx.bin`:
`d3b6e9a39e83f15ecd836a0b85a791da62dc9d22be56098b181b8e73e10c23a8`
(3,418,300 bytes, `--ram 160`).

## Memory

`--ram` is the guest linear memory in MiB, fixed at build time. The seed itself
uses 160. A guest `phx` compiled with `--entry cli/Phx.main` needs at least 128
MiB of `--ram` to compile a project and 160 is recommended; below 128,
`phx build` refuses with an explanation. When another program runs out of heap
it traps `unreachable` and exits with code 129, without further explanation.

## Semihosting limits

No directory listing (use `phx.files`), no directory creation (the parent must
exist before writing a file), no distinction between files and directories,
command-line arguments cannot contain spaces, and there is no
`phx test --backend engine` (the guest has no Wasm engine; the interpreter and
RV32 backends work).
