# 编译器内部

编译器本身就是一个 Phyx 项目，其目录结构与数据流一一对应：

```text
源码 ─Lex─▶ 记号 ─Parse─▶ ParsedModule ─Expand─▶ ModuleAst ─Check─▶ Tir ─Gen─▶ Wasm ─Encode─▶ .wasm
```

| 目录 | 职责 |
| --- | --- |
| `std/` | 编译器使用的标准库 |
| `base/` | 字符串、诊断、环境与共享常量 |
| `syntax/` | 词法分析、语法分析、语法树与十进制浮点字面量 |
| `module/` | 模块路径解析与参数化模块展开 |
| `ir/` | 类型表、检查后的 IR（`Tir`）、布局与 Wasm 操作码 |
| `sema/` | 类型检查、常量折叠与流分析（搬走与独占访问） |
| `wasm/` | Wasm 模型、编码器、解码器、验证器与解释器 |
| `gen/` | `Tir` → Wasm 以及堆运行时 |
| `codegen/` | 各原生后端共用的骨架 |
| `backend/` | Wasm → RV32，包括软件浮点下沉 |
| `a64/`、`rv64/`、`x64/` | Wasm → AArch64、RV64 与 x86-64 后端 |
| `image/` | ELF、Mach-O、Multiboot 容器与 ad-hoc 签名 |
| `rv32/` | RV32 编码器、CPU 仿真器与总线 |
| `observe/`、`ref/` | 剖析、陷阱位置与参考解释器 |
| `tool/`、`sys/`、`driver/` | 格式化器、清单、依赖图；宿主 `Sys`；流水线 |
| `cli/` | `phx` 命令行 |

依赖关系按以下方向分层：`std → base → 前端 → wasm → gen → 目标后端 → 观测与执行 → 工具与宿主 → 入口`。编译器自身的 `layers` 测试会强制检查该规则；同一目录内的模块可以循环引用。

## 数据结构

Phyx 没有递归类型，编译器也遵循同样的设计：

- 语法树存放在节点枚举池中，节点之间通过整数下标相互引用。
- 子节点列表用指向旁表的 `(start, count)` 表示。
- 名称是驻留的整数符号（`Strs`），类型也经过驻留（`Tys`）。
- 检查结果写入旁表，而不是写回 AST 节点。
- 编译器不使用异常：可能失败的函数返回 `Result(i32, Errs)`，调用者使用 `try`。
- 编译器不使用闭包与 Map/Set，而是依赖 `IntMap`、`StrMap` 和 `[*]T`。

这样，编译器自身也遵守它向用户保证的内存安全规则。

## Wasm 驱动协议

编译器的 Wasm 构建（`Main.phx`）提供一个供演练场和测试使用的驱动：通过 `Host.peek` 与 `Host.recv` 读取请求，通过 `Host.send` 写回响应。第一个请求包含四个小端 32 位字：flags（bit 0 编译测试块，bit 1 包含行号信息）、`stackBytes`、`maxPages` 和文件数。之后每个文件对应两个请求：不带 `.phx` 的模块名，以及文件内容。响应以 `0` 开头时后接 `.wasm` 字节；以 `1` 开头时后接诊断文本，每行一条 `file:line: message`。浏览器演练场直接使用该协议。

## 自举

完整工具链都用 Phyx 编写。`compiler/seed/` 下的种子就是它的 RV32 镜像。`scripts/check-selfhost.sh` 先从种子构建第 1 代，再构建第 2 代和第 3 代，并要求第 2 代与第 3 代逐字节相同。`lang/tests` 中的测试套件也用 Phyx 编写，通过 `phx test` 运行。

## 延伸阅读

- 命令、项目清单与目标平台见 `lang/spec/toolchain.md`。
- 目录结构与数据模型见 `lang/compiler/README.md`。
- 当前实现笔记与限制见 `lang/compiler/NOTES.md`。
