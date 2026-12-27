# 目标平台与自举

本页回答两个问题：`phx build` 可以生成哪些镜像，以及自举编译器如何从 RV32 seed 引导。编译器的源码级视图见[编译器内部](compiler-internals.md)。

## 选择目标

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

![AArch64、RV64、x86-64 的目标矩阵与容器布局图](../assets/diagrams/09-aarch64-rv64-x86-64-backends-and-image-containers.zh.svg)

*图 09. 各目标的寄存器帧、Emitter 与运行时支持；ELF64、Mach-O、Multiboot、CodeSign 容器布局。图为示意，不是按比例绘制。*

`--ram` 以 MiB 为单位设置来宾线性内存（默认 4）。构建 `phx` 自身时需要 `--ram 160`；小于 128 的值会被拒绝并给出说明。macOS 镜像采用 ad-hoc 签名；对外分发需要 Apple 签名与公证，0.1.0 尚未提供。

## 原生目标如何共享后端

![原生后端共享骨架与 RV32 机器的 UML component 图与 CPU block 图](../assets/diagrams/08-native-backend-skeleton-and-rv32-machine.zh.svg)

*图 08. `backend/` 把已验证的 `Wasm.Module` 翻译为 RV32；`rv32/` 包含编码器、CPU 仿真器与总线。`codegen` package 提供各原生目标共享的骨架。*

RV32 后端是共享设计的参考：`Translate` 组合 `Func`、`Frame`、`Num`、`Lower`、`Runtime`、`Sysimp`、`F32Src`，`rv32/` 目标包提供 `Emit`、`Isa` 与 `Abi`。AArch64、RV64 和 x86-64 复用该骨架，替换目标相关部分。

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

## 从 seed 引导

![自举种子与发布流水线的 UML activity 图与产物数据流](../assets/diagrams/13-bootstrap-seed-and-release-pipeline.zh.svg)

*图 13. seed 到固定点的自举循环，以及带 tag 的发布产物流。*

`lang/compiler/seed/phx.bin` 是完整工具链的 RV32 semihosting 镜像，构建命令如下：

```sh
phx build lang/compiler --target rv32 --entry cli/Phx.main --ram 160 -o lang/compiler/seed/phx.bin
```

为宿主平台构建原生 `phx`：

```sh
scripts/build-phx.sh x86_64-macos      # 或 aarch64-macos、x86_64-linux、aarch64-linux
```

脚本会在 QEMU 中运行 seed。`qemu-system-riscv32` 必须在 `PATH` 中，或通过 `PHYX_QEMU` 指定路径。生成的二进制位于 `out/phx-<target>`。

## 固定点

```sh
scripts/check-selfhost.sh <target>
```

1. seed 生成原生 `phx`（第 1 代）。
2. 第 1 代编译编译器（第 2 代）。
3. 第 2 代编译编译器（第 3 代）。
4. 第 2 代与第 3 代必须逐字节相同。

seed 落后于源码时，第 1 代与第 2 代可能不同。seed 是引导阶段的信任起点，也是这份源码树的构建产物；自举工具链可以逐字节重建它，不需要任何第二套实现。

修改宿主接口（`sys/Sys` 中的 extern 函数）后需要重建两代：旧 seed → 第 1 代 → 第 2 代 → 第 3 代，要求第 2 代与第 3 代一致，并提交第 2 代。详细步骤见 `lang/compiler/seed/README.md`。

## 重建 seed

有现成的原生 `phx` 时：

```sh
PHX=out/phx-x86_64-macos scripts/build-seed.sh
```

同时更新 seed README 中记录的 SHA-256。seed 落后于源码不会影响编译正确性；重新构建自然会得到不同的字节。

## 唯一的引导产物

`lang/compiler/seed/phx.bin` 是唯一的引导输入，包含完整工具链；它可以由 `scripts/build-seed.sh` 从这份源码树重建。编译器、命令行、库、后端、仿真器、格式化器和剖析器，以及测试全部用 Phyx 实现。

## 继续阅读

- [工具链](toolchain.md)：驱动与宿主边界。
- [编译器内部](compiler-internals.md)：流水线与 Wasm 模型。
- [验证与测试](verification.md)：围绕固定点的检查项。
