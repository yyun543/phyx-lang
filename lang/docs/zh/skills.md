# Agent 技能

Phyx 在仓库的 `skills/phyx/` 中提供官方 Agent Skill。它把 Phyx 作者使用的语言规则、内存模型、工具链流程、编译器和验证检查清单交给任意 AI 编程代理。它在保证体系中的位置见[图 14](architecture.md)与[验证与测试](verification.md)。

## 技能覆盖范围

- **语言使用**：类型、运算符、模块、模式匹配、`par`、`Result`、参数化模块与测试
- **内存与所有权**：值语义、引用仅限一次调用、内存独占访问、`move`、`vec.copy`、栈与堆
- **标准库**：`Text`、`Result`、映射、`Json`、`Bytes`、哈希，以及可选的 `Int64`/`Float64` 库
- **工具链与目标**：`phx` 命令、`phx.json`、原生镜像、QEMU、RV32 种子与安装
- **编译器开发**：流水线分层、目录职责、数据结构、修改流程、种子规则与评审清单
- **验证与测试**：正向/负向测试、后端矩阵、quickstart、自举不动点与形式化义务
- **系统与应用开发**：项目布局、确定性设计、宿主边界、资源限制、性能剖析与架构模式
- **故障排查**：常见诊断及修复方法

技能采用渐进式披露：`SKILL.md` 是入口，只引导代理阅读当前任务真正需要的参考文件。

## 安装

把整个 `skills/phyx/` 目录（包括 `references/` 和 `examples/`）复制到代理的技能目录，例如：

```text
.claude/skills/phyx/
.agents/skills/phyx/
~/.claude/skills/phyx/
```

只支持单个技能文件的工具可以直接指向 `skills/phyx/SKILL.md`，并保证 `references/` 位于同一目录。Frontmatter 声明 `name: phyx`，在 `.phx` 工作、`phx` 命令、标准库、目标平台、编译器和自举任务上触发。

## 验证技能

```sh
node skills/tests/check-skills.mjs out/phx-x86_64-macos
# 或
scripts/check-skills.sh out/phx-x86_64-macos
```

检查包括：技能结构、frontmatter、相对链接、关键语言事实、不得出现外部实现引用，并在 `phyx`、`interp`、`rv32` 三个后端运行示例，同时在临时项目中验证标准库和可选库示例。`scripts/verify.sh` 与 CI 都会运行这项检查。

技能源码与示例见 <https://github.com/yyun543/phyx-lang/tree/main/skills/phyx>。

## 推荐提示词

- “为 Phyx 编译器新增一条经过检查的语言规则，并同步规范、测试、双语文档与验证义务。”
- “用 Phyx 编写一个确定性的 JSON 处理应用，并在所有后端测试。”
- “审查这个 Phyx 程序的所有权、内存独占访问、纯函数与确定性问题。”
- “实现一个编译器编译遍，并更新自举固定点。”

技能提供的是经过测试的指导和示例，不能替代实际运行 `phx check`、`phx test` 和仓库中的验证检查。

## 继续阅读

- [验证与测试](verification.md)：技能所描述的检查项。
- [架构图](architecture.md)：系统与保证体系。
- `skills/phyx/SKILL.md`：技能入口。
