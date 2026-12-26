# 工具链

`phx` 由 Phyx 写成，并从引导种子构建。

## 命令

```sh
phx check [dir] [--json]        类型检查，报告全部错误
phx build [dir] -o out.wasm [--target T] [--entry name] [--ram MiB]
phx test  [dir] [--backend B]   运行全部测试块
phx fmt   [dir] [--check]       原地格式化，或检查格式
phx run   [dir] [--entry name] [--backend B] [int args...]
phx prof  [dir] [--entry name] [args...]
phx lock  [dir]                 将依赖哈希写回 phx.json
phx deps  [dir] [--json]        输出模块依赖图与环
phx doc   [dir]                 列出 pub 签名与文档注释
phx files [dir]                 生成 phx.files
phx vm    [--ram MiB] image [args...]
```

退出码：`0` 表示成功，`1` 表示代码存在错误，`2` 表示用法错误。

`--backend` 接受 `phyx`（参考解释器）、`interp`（工具链内置的 Wasm 解释器）与 `rv32`（翻译为 RV32 后仿真执行）。原生 `phx` 不内嵌 WebAssembly 引擎，因此不支持 `--backend engine`。`phx test` 与 `phx run` 默认使用 `interp`；`phx run` 打印整数返回值，遇到陷阱时在 stderr 输出 `trap: kind | location`。

## 诊断

诊断格式为 `file:line: message`，通常不仅说明问题，还会给出修复方法。`--json` 会输出机器可读的数组。

典型诊断包括：

- 未知名称及最接近的候选（`did you mean ...`）；
- 调用处缺少 `mut`；
- 用 `let b = a` 复制 `[*]T`；
- 重叠的 `mut` 实参，并指出两条访问路径；
- 函数栈帧大于栈区，并给出两个大小与三种可选修复方式；
- Rust 风格的数组类型，并提示改写为 `[N]T`。

## 项目清单

`phx.json` 的所有字段均为可选；未知字段会被拒绝。

```json
{
  "entry": "Main.main",
  "stackBytes": 65536,
  "maxPages": 256,
  "deps": { "std": "blake2s:…" }
}
```

允许使用 `note` 字段书写面向人的备注，因为 JSON 本身不支持注释。

## 运行时模型

- 栈区在编译期确定，并在函数入口检查。大于整个栈区的栈帧会在编译期被拒绝。
- 堆仅用于 `[*]T`，通过 `memory.grow` 按需增长，上限为 `maxPages`。
- 堆耗尽会触发 `unreachable` 陷阱。裸机程序以退出码 129 结束，没有更多提示。

## 可观测性

`phx prof` 按函数和行报告 RV32 指令数。陷阱和测试失败会附带位置，例如
`Main.f line 3 (called from Main.main line 9)`。调试信息保存在旁路表中，不会改变生成的 Wasm 模块或原生镜像的字节。详见[可观测性](observability.md)。
