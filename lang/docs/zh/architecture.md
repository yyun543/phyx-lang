# 架构图

本页是 Phyx 的视觉索引。14 张图从系统边界一路展开到编译器、内存模型、运行时、原生后端、工具链、验证体系与 Agent Skill。每张图都有中文和英文版本，可编辑的源文件与导出文件位于 `lang/docs/diagrams/`。

建议先看 **图 01** 建立系统视图。参与编译器开发时，接着看 **图 02–04**；关注运行时与目标平台时，继续看 **图 05–09**。最后一组覆盖执行、工具链、标准库、交付和保证体系。

这些图用来辅助理解，不替代 `lang/spec/` 中的规范性规则。每张图的说明都链接到更详细的文档。

| 分组 | 图号 | 回答的问题 |
| --- | --- | --- |
| 系统与编译器 | 01–04 | 有哪些主要组件？源码如何变成经过检查的模块？ |
| 内存与运行时 | 05–07 | 所有权与访问规则是什么？IR、内存、Wasm 与堆如何配合？ |
| 原生目标与镜像 | 08–09 | 共享后端如何生成 RV32、AArch64、RV64、x86-64 镜像？ |
| 执行、工具链与交付 | 10–13 | 源码位置如何还原？驱动如何使用宿主？标准库交付什么？工具链如何自举？ |
| 验证体系与 Agent Skill | 14 | 每条不变量由什么证据支撑？Agent Skill 位于哪里？ |

## 1. 系统与编译器

### 图 01 — Phyx 语言架构：语义、编译与保证

![Phyx 语言、编译器、标准库、运行时与保证体系的 C4 Container 图](../assets/diagrams/01-phyx-language-architecture-semantics-compilation-assurance.zh.svg)

*图 01. C4 Container 视图：开发者与 AI Agent 使用 CLI、自举编译器、标准库以及运行时和目标平台；规范与保证体系为这些部分提供支撑。参见[快速上手](getting-started.md)与[编译器内部](compiler-internals.md)。*

### 图 02 — 编译器数据流与分层依赖

![Phyx 编译器的产物数据流与 UML package 图](../assets/diagrams/02-phyx-compiler-dataflow-and-layered-dependencies.zh.svg)

*图 02. 产物数据流（`Lex → Parse → Expand → Check → Gen → Encode`）以及强制依赖方向的分层 package。参见[编译器内部](compiler-internals.md)。*

### 图 03 — 前端：语法与模块展开

![Phyx 前端的 AST 对象图与产物数据流](../assets/diagrams/03-frontend-syntax-and-module-expansion.zh.svg)

*图 03. 前端把源码变成 token、ParsedModule 与展开后的模块；AST 用对象图表示，名称通过 intern 符号和 side table 管理。参见[编译器内部](compiler-internals.md)。*

### 图 04 — 检查器：类型系统与声明

![Phyx 检查器的 UML class 图与 activity 图](../assets/diagrams/04-checker-type-system-and-declarations.zh.svg)

*图 04. 检查器共享的状态（`Strs`、`Ast`、`Tys`、`Tir`）以及填充这些状态的声明阶段。参见[编译器内部](compiler-internals.md)与[内存模型](memory-model.md)。*

## 2. 内存与运行时

### 图 05 — 所有权、独占访问与纯函数

![所有权、独占访问与纯函数的状态机与 decision table](../assets/diagrams/05-checker-ownership-exclusive-access-and-pure-functions.zh.svg)

*图 05. `[*]T` 的所有权状态机，以及独占访问与纯函数检查使用的 decision table。参见[内存模型](memory-model.md)。*

### 图 06 — IR、内存布局与 ABI

![字节级内存布局与 ABI word layout](../assets/diagrams/06-ir-memory-layout-and-abi.zh.svg)

*图 06. 线性内存分区、类型字节布局与 Wasm ABI word layout。参见[内存模型](memory-model.md)。*

### 图 07 — Wasm 生成与运行时

![Wasm 生成与运行时的 UML component 图与 allocator 状态机](../assets/diagrams/07-wasm-generation-and-runtime.zh.svg)

*图 07. `gen/` 与 `wasm/` 如何生成、验证、编码、解码并执行 `Wasm.Module`，以及堆分配器如何在 free list 与 bump pointer 之间迁移。参见[编译器内部](compiler-internals.md)。*

## 3. 原生目标与镜像

### 图 08 — 原生后端共享骨架与 RV32 机器

![原生后端共享骨架与 RV32 机器的 UML component 图与 CPU block 图](../assets/diagrams/08-native-backend-skeleton-and-rv32-machine.zh.svg)

*图 08. 共享的 `codegen` 骨架、RV32 后端组件与仿真器 CPU block。参见[目标平台与自举](targets.md)。*

### 图 09 — AArch64、RV64、x86-64 后端与镜像容器

![AArch64、RV64、x86-64 的目标矩阵与容器布局图](../assets/diagrams/09-aarch64-rv64-x86-64-backends-and-image-containers.zh.svg)

*图 09. 各目标的寄存器帧、Emitter、运行时支持，以及 ELF64、Mach-O、Multiboot、CodeSign 容器布局。参见[目标平台与自举](targets.md)。*

## 4. 执行、工具链与交付

### 图 10 — 参考解释器与可观测性

![参考解释器的 UML sequence 图与可观测性的 trace 图](../assets/diagrams/10-reference-interpreter-and-observability.zh.svg)

*图 10. 参考解释器的调用顺序，以及把 `PC` 或 trap frame 还原为源码位置的 side table 查询。参见[可观测性](observability.md)。*

### 图 11 — 工具链驱动与宿主边界

![Phyx 工具链驱动与宿主边界的 UML component 图与 sequence 图](../assets/diagrams/11-toolchain-driver-and-host-boundary.zh.svg)

*图 11. CLI、host driver、pipeline、tool、`sys/Sys` 与 `Host` 的关系，以及 `phx build` 的调用顺序。参见[工具链](toolchain.md)。*

### 图 12 — 标准库与可选库

![标准库与可选 root module 的 UML component dependency 图](../assets/diagrams/12-standard-library-and-optional-libraries.zh.svg)

*图 12. `std/` 模块、实际依赖关系，以及可选的 `Int64.phx` 与 `Float64.phx` root module。参见[模块与标准库](modules-and-stdlib.md)。*

### 图 13 — 自举种子与发布流水线

![自举种子与发布流水线的 UML activity 图与产物数据流](../assets/diagrams/13-bootstrap-seed-and-release-pipeline.zh.svg)

*图 13. seed 到固定点的自举循环，以及带 tag 的发布产物流。参见[目标平台与自举](targets.md)。*

## 5. 验证体系与 Agent Skill

### 图 14 — 验证体系与 Agent Skill 架构

![验证体系与 Agent Skill 的 UML component 图与 traceability matrix](../assets/diagrams/14-verification-system-and-agent-skill-architecture.zh.svg)

*图 14. 从规范到可执行证据与 formal obligation 的保证组件，INV-01…INV-12 的 traceability matrix，以及 Agent Skill。参见[验证与测试](verification.md)与 [Agent 技能](skills.md)。*

## 图表源文件

可编辑的 draw.io 源文件与完整尺寸导出位于
[`lang/docs/diagrams/`](https://github.com/yyun543/phyx-lang/tree/main/lang/docs/diagrams)。
所有图都由 `lang/docs/diagrams/tools/` 下的脚本生成，并可重新导出为 SVG 与 PNG。文档内嵌的是 `lang/docs/assets/diagrams/` 中的 SVG 版本。
