# 验证与测试

Phyx 目前处于 pre-1.0。语言可靠性由多层相互独立的证据支撑，每一层都有对应的目录和仓库检查入口。这些层次刻意保持分离：通过的测试不是证明，计划中的证明在相应产物出现前也不算证据。

## 保证体系与 traceability

![验证体系与 Agent Skill 的 UML component 图与 traceability matrix](../assets/diagrams/14-verification-system-and-agent-skill-architecture.zh.svg)

*图 14. 规范、可执行证据、formal obligation 与 Agent Skill；traceability matrix 把 INV-01…INV-12 映射到规范、测试、负向测试与当前状态。*

组件视图回答*证据在哪里*；矩阵回答*每个不变量由哪些产物支撑*。0.1.0 中，INV-01 与 INV-11 为 `TESTED`，其余为 `PLANNED`；没有任何 obligation 为 `PROVEN`。

## 选择最小但足够的检查

| 改动 | 先运行 |
| --- | --- |
| 文档或链接 | `node scripts/check-docs.mjs` |
| Phyx 源码或编译器逻辑 | `phx check`、`phx fmt --check`，然后 `phx test lang/tests` |
| 后端或目标平台 | `scripts/test-backends.sh`，然后 `scripts/check-selfhost.sh` |
| 宿主接口或 seed 变更 | [目标平台与自举](targets.md)中的两代流程 |
| Agent Skill 结构或示例 | `scripts/check-skills.sh` |
| 报告较大改动前 | `scripts/verify.sh` |

## 证据分层

| 层次 | 位置 | 它建立的事实 |
| --- | --- | --- |
| 规范性规范 | `lang/spec/` | 符合规范的实现必须遵守的规则 |
| 正向测试 | `lang/tests/*.phx` | 必须成功编译并通过的可执行程序 |
| 负向测试 | `lang/tests-reject/` | 必须被拒绝且给出指定诊断的错误程序 |
| 后端矩阵 | `scripts/test-backends.sh` | 同一套测试在 `phyx`、`interp`、`rv32` 上全部通过 |
| 自举固定点 | `scripts/check-selfhost.sh` | 第 2 代与第 3 代编译器逐字节相同 |
| 种子一致性 | `scripts/test.sh` | 仓库中的 RV32 seed 可由当前源码逐字节重建 |
| 入门流程冒烟测试 | `scripts/check-quickstart.sh` | 文档中的安装与运行命令确实可用 |
| Agent Skill 检查 | `scripts/check-skills.sh` | 技能结构、链接、事实与经过测试的示例 |
| 形式化义务 | `lang/formal/` | 计划由机器检查的性质清单 |

完整清单（包括计划采用的证明方法）见 [`lang/formal/obligations.md`](https://github.com/yyun543/phyx-lang/blob/main/lang/formal/obligations.md)。0.1.0 不宣称任何机器检查的证明。

## 运行检查

若 `PATH` 中有原生 `phx`（或位于 `out/phx-<target>`）：

```sh
phx check lang/compiler
phx fmt --check lang/compiler
phx test lang/tests
phx test lang/tests --backend phyx
phx test lang/tests --backend interp
phx test lang/tests --backend rv32
scripts/check-rejects.sh out/phx-<target>
scripts/check-quickstart.sh out/phx-<target>
scripts/check-selfhost.sh <target>
scripts/check-skills.sh out/phx-<target>
```

`scripts/verify.sh` 会对一个宿主目标运行固定点、测试脚本、后端矩阵与技能检查。CI 在 Linux 和 macOS 上运行该脚本，然后检查双语文档是否成对。

负向测试由若干目录组成：每个目录的 `Main.phx` 必须编译失败，并包含 `expect.txt` 中给出的诊断片段。当前覆盖搬走后的动态数组、重叠的 `mut` 实参、非纯函数访问模块变量、未穷尽的 `match`、隐式复制 `[*]T`、过大的栈帧和类型不匹配。

## 形式化验证

`lang/formal/` 为将来的机器检查工作预留了结构：

- `obligations.md`：不变量、规范引用、现有证据、计划采用的证明方法和状态（`TESTED`、`PLANNED`、`PROVEN`）；
- `semantics/`：机械化操作语义（预留）；
- `proofs/`：类型与流分析可靠性、内存安全、独占访问、确定性和翻译可靠性（预留）；
- `translation/`：Wasm 及各原生后端的翻译验证（预留）。

语言实现保持 100% Phyx。证明助手与测试框架属于开发工具，构建或运行 `phx` 都不需要它们。

## 信任边界

即使引入证明，宿主操作系统、QEMU、证明助手的内核以及 seed 的初始来源仍然属于可信计算基。目标是让边界清晰可见并逐步缩小，而不是隐藏它。

## 增加一条规则

1. 在 `lang/spec/` 中写明规范。
2. 在 `lang/tests/` 中至少添加一个可执行测试：一个 `test "..."` 块，或一个 `lang/tests-reject/<name>/` 目录（含 `Main.phx` 与 `expect.txt`）。
3. 在 `lang/formal/obligations.md` 中更新对应 obligation。
4. 若规则对用户可见，同时更新 `lang/docs/en/` 与 `lang/docs/zh/`。
5. 先运行最小检查，再在报告前运行 `scripts/verify.sh`。

## 继续阅读

- [编译器内部](compiler-internals.md)：被测试的流水线。
- [目标平台与自举](targets.md)：固定点与 seed 检查。
- [Agent 技能](skills.md)：技能如何打包这些指导。
- [架构图](architecture.md)：系统视觉索引。
