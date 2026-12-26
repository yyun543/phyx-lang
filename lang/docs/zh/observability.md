# 可观测性

Phyx 力求在不增加生成程序运行开销的前提下，告诉你**出了什么问题、位于何处、如何修复**。

## 编译期诊断

`phx check` 一次报告它能够发现的全部错误，而不是在第一个错误处停止。诊断格式为 `file:line: message`，当写法与常见语言不同时，会直接给出修复方式：

- `unknown name x (did you mean y?)`；
- `this function has 2 parameters: (a: i32, b: i32)`；
- 调用处缺少 `mut`；
- `a` 为 `[*]T` 时写了 `let b = a`，提示改用 `vec.copy(a)` 或 `move a`；
- `mut` 实参路径重叠，并指出两条访问路径；
- 使用 Rust 风格数组类型，并提示改写为 `[N]T`；
- 栈帧大小超过栈区，并给出两个数值与三种修复方式。

`phx check --json` 会把同样的诊断输出为结构化对象。

## 陷阱

陷阱会终止程序并报告类别：`unreachable`、`divide by zero`、
`out of bounds memory access`、`integer overflow` 或 `call stack exhausted`。参考解释器与工具链还会给出源码位置和调用栈：

```text
Main.f line 3 (called from Main.main line 9)
```

发生下标越界时，参考解释器会附上有效范围，例如 `index 9 out of range 0..4`；断言失败时则附上条件表达式和可选说明。所有编译后端使用相同的位置格式。

调试信息（函数名与行号）存放在旁路表中，不存在于生成的二进制里。增加或移除调试信息不会改变 Wasm 模块或原生镜像的任何一个字节，测试套件会验证这一点。只有发生陷阱时才会还原位置。

## 剖析

`phx prof <目录> --entry Main.main` 在 RV32 仿真器上运行程序，按函数和按行输出 RV32 指令数。指令数是确定的，因此对同一输入进行剖析的结果可复现。

在考虑 SIMT 或原生优化之前，可以先用 `phx prof` 定位热点循环。同一程序在不同后端上，各函数的指令占比可以直接比较。

## 确定性

Phyx 程序无法直接访问挂钟时间，也不存在线程调度。随机数与外部输入只能通过 `extern fn` 宿主调用（`Host`）进入，因此不导入任何宿主接口的程序完全确定。`par` 按规范与求值顺序无关，目前串行求值；未来的并行后端不得改变其结果。

## 阅读失败的测试

`phx test` 会为每个失败输出一行：

```text
FAIL module test name: Main.f line 7 (assert x == 3: one plus one is not three)
```

测试失败时，工具链会在参考解释器中重新运行以取得详细说明。通过的测试不会承担这项开销。
