# 目标平台与自举

## 支持的目标

`phx build --target T` 可为以下目标生成可运行镜像：

| 目标 | 镜像 | 运行环境 |
| --- | --- | --- |
| `rv32` | 加载于 `0x80000000` 的 RV32 平坦镜像 | QEMU `virt`，RISC-V semihosting |
| `aarch64` | AArch64 平坦镜像 | QEMU `virt`（`cortex-a57`），semihosting |
| `aarch64-linux` | 静态 ELF64 | Linux 或 QEMU aarch64 Linux |
| `aarch64-macos` | ad-hoc 签名 Mach-O | macOS arm64 |
| `rv64` | RV64 平坦镜像 | QEMU `virt`，RVA22 CPU |
| `rv64-linux` | 静态 ELF64 | Linux riscv64 |
| `x86_64` | Multiboot 平坦镜像 | QEMU `q35`；仅串口输出与退出码，无文件 I/O |
| `x86_64-linux` | 静态 ELF64 | Linux x86-64 |
| `x86_64-macos` | ad-hoc 签名 Mach-O | macOS x86-64（含 Rosetta） |

`--ram` 以 MiB 为单位设置来宾线性内存（默认 4）。构建 `phx` 自身时需要 `--ram 160`；小于 128 的值会被拒绝并给出说明。macOS 镜像采用 ad-hoc 签名；对外分发需要 Apple 签名与公证，0.1.0 尚未提供。

## 运行镜像

RV32 裸机镜像通过 semihosting 进行文件 I/O 并接收命令行参数：

```sh
qemu-system-riscv32 -M virt -m 1024M -display none -serial none -monitor none -bios none \
  -device loader,file=app.bin,addr=0x80000000,cpu-num=0 \
  -semihosting-config enable=on,target=native,arg=run,arg=-o,arg=...
```

RV32 镜像也可以在内置仿真器上运行：

```sh
phx vm --ram 16 image.bin 1 2 3
```

semihosting 参数不能包含空格，来宾也不能列目录；因此项目需要提供 `phx.files` 清单。

## 从种子引导

`lang/compiler/seed/phx.bin` 是完整工具链的 RV32 semihosting 镜像，构建命令如下：

```sh
phx build lang/compiler --target rv32 --entry cli/Phx.main --ram 160 -o lang/compiler/seed/phx.bin
```

为宿主平台构建原生 `phx`：

```sh
scripts/build-phx.sh x86_64-macos      # 或 aarch64-macos、x86_64-linux、aarch64-linux
```

脚本会在 QEMU 中运行种子。`qemu-system-riscv32` 必须在 `PATH` 中，或通过 `PHYX_QEMU` 指定路径。生成的二进制位于 `out/phx-<target>`。

## 固定点

```sh
scripts/check-selfhost.sh <target>
```

1. 种子生成原生 `phx`（第 1 代）。
2. 第 1 代编译编译器（第 2 代）。
3. 第 2 代编译编译器（第 3 代）。
4. 第 2 代与第 3 代必须逐字节相同。

种子落后于源码时，第 1 代与第 2 代可能不同。种子是引导阶段的信任起点，也是这份源码树的构建产物；自举工具链可以逐字节重建它，不需要任何第二套实现。

修改宿主接口（`sys/Sys` 中的 extern 函数）后需要重建两代：旧种子 → 第 1 代 → 第 2 代 → 第 3 代，要求第 2 代与第 3 代一致，并提交第 2 代。详细步骤见 `lang/compiler/seed/README.md`。

## 重建种子

有现成的原生 `phx` 时：

```sh
PHX=out/phx-x86_64-macos scripts/build-seed.sh
```

同时更新种子 README 中记录的 SHA-256。种子落后于源码不会影响编译正确性；重新构建自然会得到不同的字节。

## 唯一的引导产物

`lang/compiler/seed/phx.bin` 是唯一的引导输入，包含完整工具链；它可以由 `scripts/build-seed.sh` 从这份源码树重建。编译器、命令行、库、后端、仿真器、格式化器、剖析器和测试全部用 Phyx 实现。
