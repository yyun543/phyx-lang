# Phyx 文档

Phyx 是一门紧凑、内存安全的系统编程语言，兼顾人类与 AI 的使用需求。它的核心设计是值语义、second-class reference、独占访问、单 owner `[*]T`、由编译器检查的 `pure fn`、确定性的 `par`，以及显式的宿主边界。工具链本身用 Phyx 自举。

## 按目标选择阅读路径

| 目标 | 阅读 |
| --- | --- |
| 安装并运行第一个程序 | [快速上手](getting-started.md) |
| 学习语言 | [语言导览](language-tour.md) |
| 理解值、引用与所有权 | [内存模型](memory-model.md) |
| 组织项目并使用标准库 | [模块与标准库](modules-and-stdlib.md) |
| 使用 `phx` 命令 | [工具链](toolchain.md) |
| 构建到其他目标或从 seed 自举 | [目标平台与自举](targets.md) |
| 参与编译器开发 | [编译器内部](compiler-internals.md) |
| 排查诊断、`trap` 与性能剖析 | [可观测性](observability.md) |
| 理解测试与保证体系 | [验证与测试](verification.md) |
| 让 AI 编程代理掌握 Phyx 背景 | [Agent 技能](skills.md) |

## 架构概览

![Phyx 语言、编译器、标准库、运行时与保证体系的 C4 Container 图](../assets/diagrams/01-phyx-language-architecture-semantics-compilation-assurance.zh.svg)

*图 01. 系统视图：接口、自举编译器、标准库以及运行时/目标平台，由规范与保证体系支撑。全部 14 张图见[架构图](architecture.md)。*

## 文档约定

- 规范性规则位于 `lang/spec/`，在网站上以 **Reference** 栏目发布。
- 代码标识符、命令与类型名使用代码格式；正文沿用实现中的术语（`token`、`side table`、`trap`、`move`、`owner`）。
- Phyx 处于 pre-1.0，破坏性改动记录在变更日志中。

## 继续阅读

- 刚接触语言：[快速上手](getting-started.md) → [语言导览](language-tour.md) → [内存模型](memory-model.md)。
- 刚接触代码库：[架构图](architecture.md) → [编译器内部](compiler-internals.md) → [工具链](toolchain.md)。
