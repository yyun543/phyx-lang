# 编译器内部

Phyx 编译器本身就是一个 Phyx 项目，其目录结构与编译流水线对应：

```text
源码 → token → ParsedModule → ModuleAst → Tir → Wasm → .wasm
      Lex     Parse        Expand    Check  Gen    Encode
```

同一个 `Tir` 也可以继续生成原生目标镜像。下面的图展示产物数据流、package 分层、AST/检查器数据模型，以及 Wasm 生成与运行时。全部 14 张图见[架构图](architecture.md)。

## 1. 流水线与 package

![Phyx 编译器的产物数据流与分层 package 图](../assets/diagrams/02-phyx-compiler-dataflow-and-layered-dependencies.zh.svg)

*图 02. `Lex → Parse → Expand → Check → Gen → Encode` 形成产物链；右侧的 package 视图强制单向依赖。*

## 2. 前端：token、AST 与模块展开

![前端的 AST 对象图与产物数据流](../assets/diagrams/03-frontend-syntax-and-module-expansion.zh.svg)

*图 03. 产物数据流（`Source → Tokens[] → ParsedModule → Expanded`）与 AST 对象图。语法树存放在类型化池中；名称和类型通过 intern 管理，子节点列表存放在 side table 中。*

关键性质：

- token 携带字节范围和种类；parser 生成带池化 AST 的 `ParsedModule`，而不是对象树。
- 子节点列表是 side list 中的 `(start, count)` 对，不是链表。
- 名称是 intern 后的整数符号（`Strs`），类型也经过 intern（`Tys`）。
- 参数化模块在检查前展开；每次实例化都有独立的模块与类型身份。
- 检查结果保存在 side table 中，不写回 AST 节点。

## 3. 检查器：共享状态与阶段

![检查器的 UML class 图与 activity 图](../assets/diagrams/04-checker-type-system-and-declarations.zh.svg)

*图 04. 检查器的共享状态与填充它的声明阶段。`Decls` 防止先用后声明；`Flow` 表示访问路径并执行重叠检查。*

检查器围绕一个 `State` 值组织：

- `Strs` intern 名称，`Ast` 保存池化语法树，`Tys` intern 类型，`Tir` 保存检查后的程序。
- `Decls` 把声明按阶段排序（类型、结构体、枚举、全局量、函数、实例等），然后才检查函数体。
- `Flow` 把访问路径表示为 root 加 steps（`STEP_FIELD`、`STEP_INDEX`、`STEP_ANY`），并判断两条路径是否重叠。源码层规则见[内存模型](memory-model.md)。
- `Ctx` 携带当前函数、局部 frame、已 `move` 的变量以及按地址传入的状态，供 flow 与调用检查使用。

所有权、独占访问与纯函数检查都在这里完成，而不是写回 AST 节点；对应的状态机和 decision table 见[图 05](architecture.md)。

## 4. Wasm 生成与运行时

![Wasm 生成与运行时的 UML component 图与 allocator 状态机](../assets/diagrams/07-wasm-generation-and-runtime.zh.svg)

*图 07. `gen/Gen` 生成 `Wasm.Module`；`Validate` 检查它，`Encode` 写出二进制，`Decode` 重建它，`Interp` 执行它。`Heap` 提供 allocator runtime；`Trap` 集中管理 trap kind。*

- `gen/Gen` 把 `Tir` 下沉为平坦的 Wasm 模块（一个线性内存空间和固定运行时布局）。
- `gen/Heap` 注入分配器运行时：`stackTop + 4*k` 处的 32 个 free-list head、`stackTop + 128` 以上的 bump allocation，以及 `memory.grow`。
- `wasm/Validate` 在 `Encode` 前检查 operand stack 与 control stack。
- `wasm/Decode` 是测试与工具使用的 round-trip 路径；`wasm/Interp` 执行同一个模型。
- 字节级布局与 Wasm ABI 见[图 06](architecture.md)。

## 5. 跨章节数据结构

Phyx 没有递归类型，编译器也遵循同样的设计：

- 语法树存放在节点枚举池中，节点之间通过整数下标相互引用。
- 子节点列表用 side list 中的 `(start, count)` 表示。
- 名称和类型都通过 intern 管理（`Strs`、`Tys`）。
- 检查结果写入 side table。
- 编译器不使用异常：可能失败的函数返回 `Result(i32, Errs)`，调用者使用 `try`。
- 编译器不使用闭包与 Map/Set，而是依赖 `IntMap`、`StrMap` 和 `[*]T`。

这样，编译器自身也遵守它向用户保证的内存安全规则。

## 6. Wasm driver protocol

编译器的 Wasm 构建（`Main.phx`）提供一个供演练场和测试使用的 driver：通过 `Host.peek` 与 `Host.recv` 读取请求，通过 `Host.send` 写回响应。第一个请求包含四个小端 32 位字：flags（bit 0 编译测试块，bit 1 包含行号信息）、`stackBytes`、`maxPages` 和文件数。之后每个文件对应两个请求：不带 `.phx` 的模块名，以及文件内容。响应以 `0` 开头时后接 `.wasm` 字节；以 `1` 开头时后接诊断文本，每行一条 `file:line: message`。浏览器演练场直接使用该协议。

## 7. 自举

完整工具链都用 Phyx 编写。`compiler/seed/` 下的种子就是它的 RV32 镜像。`scripts/check-selfhost.sh` 先从种子构建第 1 代，再构建第 2 代和第 3 代，并要求第 2 代与第 3 代逐字节相同。`lang/tests` 中的测试套件也用 Phyx 编写，通过 `phx test` 运行。

目标矩阵、镜像容器、固定点与 seed 重建流程见[目标平台与自举](targets.md)。

## 附录：目录映射

| 目录 | 职责 |
| --- | --- |
| `std/` | 编译器使用的标准库 |
| `base/` | 字符串、诊断、环境与共享常量 |
| `syntax/` | 词法分析、语法分析、语法树与十进制浮点字面量 |
| `module/` | 模块路径解析与参数化模块展开 |
| `ir/` | 类型表、检查后的 IR（`Tir`）、布局与 Wasm 操作码 |
| `sema/` | 类型检查、常量折叠与流分析（所有权与访问） |
| `wasm/` | Wasm 模型、编码器、解码器、验证器与解释器 |
| `gen/` | `Tir` → Wasm 以及堆运行时 |
| `codegen/` | 各原生后端共用的骨架 |
| `backend/` | Wasm → RV32，包括软件浮点下沉 |
| `a64/`、`rv64/`、`x64/` | Wasm → AArch64、RV64 与 x86-64 后端 |
| `image/` | ELF、Mach-O、Multiboot 容器与 ad-hoc 签名 |
| `rv32/` | RV32 编码器、CPU 仿真器与总线 |
| `observe/`、`ref/` | 剖析、trap 位置与参考解释器 |
| `tool/`、`sys/`、`driver/` | 格式化器、清单、依赖图；宿主 `Sys`；流水线 |
| `cli/` | `phx` 命令行 |

依赖方向为：`std → base → 前端（syntax、module、ir、sema）→ wasm → gen → 目标后端 → 观测与执行 → 工具与宿主 → 入口`。编译器自身的 `layers` 测试会强制检查该规则；同一目录内的模块可以互相引用。

## 延伸阅读

- [内存模型](memory-model.md)：所有权、独占访问、纯函数与字节布局。
- [工具链](toolchain.md)：CLI 命令、宿主边界与诊断。
- [验证与测试](verification.md)：测试、后端矩阵与 formal obligation。
- `lang/spec/toolchain.md`：命令与目标平台的规范规则。
- `lang/compiler/README.md`：目录结构与数据模型。
