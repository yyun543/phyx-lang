# Phyx

**官方网站：<https://phyx-lang.com/>** · [文档](https://phyx-lang.com/docs/) · [架构图](https://phyx-lang.com/zh/docs/architecture) · [在线演练场](https://phyx-lang.com/playground) · [下载](https://phyx-lang.com/downloads/) · [English](README.md) · [简体中文](README.zh-CN.md)

Phyx 是一门紧凑、内存安全的系统编程语言，兼顾人类与 AI 的使用需求。

> **PHYX Harmonizes You & X**——让人与 X 协同共鸣。人类直觉与 AI 生成的代码在同一个确定性语法下对齐，降低心智负担。*兼顾人类可读性与 AI 生成友好性的内存安全、无畏并发与确定性语义。*

- **无需 GC 的内存安全。** 采用值语义；引用是二等公民；堆上唯一的对象是拥有型动态数组，其生命周期由编译器确定。
- **设计即保障确定性。** 编译器检查 `pure fn`；并发通过按下标生成的 `par` 表达式表达，数据竞争无法写出。执行结果确定；真正的并行后端尚未实现。
- **自举。** 编译器、命令行工具、标准库、各后端、格式化器、剖析器和仿真器都用 Phyx 编写。RV32 种子可以从源码重建完整工具链。
- **多目标支持。** 支持 Wasm、RV32、RV64、AArch64 和 x86-64，可生成裸机、Linux 与 macOS 镜像。
- **内置可观测性。** 精准到行的陷阱与调用栈、基于指令计数的剖析器，以及会说明修复方法的诊断信息。

Phyx 目前处于 pre-1.0，次要版本之间语法与语义仍可能变化。

## 架构

![Phyx 语言、编译器、标准库、运行时与保证体系的 C4 Container 图](lang/docs/diagrams/png/01-phyx-language-architecture-semantics-compilation-assurance.zh.png)

Phyx 由四个交付容器——CLI 接口、自举编译器、标准库、运行时与目标平台——以及一个横跨各部分的规范与保证容器组成。宿主边界是显式的：CLI 使用 `sys/Sys`，Wasm driver 使用 `Host`，浏览器演练场通过 Wasm driver 进入同一个编译器 pipeline。

[架构图](https://phyx-lang.com/zh/docs/architecture)覆盖系统、编译器、内存模型、运行时、原生目标、工具链、标准库、自举流水线、验证体系与 Agent Skill。下表是架构主题到详细文档的快速索引：

| 架构主题 | 详细文档 | 图号 |
| --- | --- | --- |
| 安装与第一个程序 | [快速上手](https://phyx-lang.com/zh/docs/getting-started) | — |
| 值、所有权、独占访问、纯函数与布局 | [内存模型](https://phyx-lang.com/zh/docs/memory-model) | 05–06 |
| 编译器 pipeline、AST、检查器与 Wasm 运行时 | [编译器内部](https://phyx-lang.com/zh/docs/compiler-internals) | 02–04, 07 |
| 工具链驱动与宿主边界 | [工具链](https://phyx-lang.com/zh/docs/toolchain) | 11 |
| 原生目标、镜像容器与自举 seed | [目标平台与自举](https://phyx-lang.com/zh/docs/targets) | 08–09, 13 |
| 标准库与可选模块 | [模块与标准库](https://phyx-lang.com/zh/docs/modules-and-stdlib) | 12 |
| 诊断、trap 与性能剖析 | [可观测性](https://phyx-lang.com/zh/docs/observability) | 10 |
| 测试、假设与保证体系 | [验证与测试](https://phyx-lang.com/zh/docs/verification) | 14 |
| Agent Skill 结构与使用 | [Agent 技能](https://phyx-lang.com/zh/docs/skills) | 14 |

全部 14 张图均有英文和中文版本，见[架构图索引](https://phyx-lang.com/zh/docs/architecture)。可编辑的 draw.io 源文件、SVG/PNG 导出与生成脚本位于 `lang/docs/diagrams/`。

## 仓库结构

| 路径 | 内容 |
| --- | --- |
| `lang/` | 语言本体：自举编译器与 `phx` 命令、标准库、Phyx 原生测试、规范与文档。除规范、文档和引导种子外，仅包含 Phyx 源码。 |
| `editors/vscode/` | Phyx 的 VS Code 扩展。 |
| `skills/` | 官方 Agent Skill（`skills/phyx/`）：语言、工具链、编译器与测试指南，以及经过测试的示例。 |
| `scripts/` | 引导、测试与发布工具（维护者脚本，不属于语言代码）。 |
| `lang/docs/diagrams/` | 架构图：可编辑的 draw.io 源文件、SVG/PNG 导出与生成脚本。 |

官方网站与在线演练场在 <https://phyx-lang.com/> 单独维护，不属于本仓库的发布产物。

发布物是 **macOS 与 Linux 的原生自举 `phx` 二进制**，以及平台无关的 RV32 种子。

## 安装

macOS 与 Linux 的原生二进制可在[下载页](https://phyx-lang.com/downloads/)获取。安装命令：

```sh
curl -fsSL https://phyx-lang.com/install.sh | sh
```

脚本会选择对应平台的压缩包，按 `SHA256SUMS` 校验后把 `phx` 安装到 `~/.local/bin`。VS Code 扩展 `phyx-0.1.0.vsix` 也在同一页面提供。

## 第一个程序

```sh
mkdir hello && cd hello
cat > Main.phx <<'EOF'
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
EOF
phx check .
phx run . --entry Main.main   # 输出 1160
```

语言指南、参考文档、标准库与工具链说明见[文档](https://phyx-lang.com/)。视觉索引从[架构图](https://phyx-lang.com/zh/docs/architecture)开始。

## 从源码构建

引导种子 `lang/compiler/seed/phx.bin` 是一个在 QEMU 中运行的 RV32 平坦镜像。它只需要 QEMU，不需要其他 Phyx 实现。可使用它构建原生 `phx`：

```sh
scripts/build-phx.sh x86_64-macos      # 或 aarch64-macos、x86_64-linux、aarch64-linux
```

环境要求与各项检查见 [scripts/README.md](scripts/README.md)。

## 测试

```sh
phx test lang/tests
```

测试套件使用 Phyx 原生测试，包含正向测试、负向编译测试（`lang/tests-reject`）、后端矩阵、自举固定点和入门流程冒烟测试；详见[验证与测试](https://phyx-lang.com/zh/docs/verification)。

## Agent 技能

官方技能位于 [`skills/phyx/`](skills/phyx/SKILL.md)。它向 AI 编程代理说明 Phyx 的语言规则、所有权模型、标准库、工具链、编译器架构、验证流程与应用模式，并提供可在全部后端运行的示例。安装方式与验证命令见 [`skills/README.md`](skills/README.md)。

## 参与贡献

提交改动前请阅读 [CONTRIBUTING.md](CONTRIBUTING.md)。Phyx 使用 [Developer Certificate of Origin](https://developercertificate.org/)，请在提交时签名：`git commit -s`。

- [行为准则](CODE_OF_CONDUCT.md)
- [安全策略](SECURITY.md)
- [治理](GOVERNANCE.md)
- [获取帮助](SUPPORT.md)

## 许可

Phyx 以 [MIT 许可](LICENSE)发布。

Copyright (c) 2026 MEGTech.
