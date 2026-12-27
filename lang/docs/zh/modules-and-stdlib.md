# 模块与标准库

Phyx 程序是由模块组成的目录，而不是由外部工具管理的包图。本页说明文件如何成为模块、参数化模块如何工作、`std/` 随附哪些模块，以及编译器自身的工作区如何组织。

## 文件与模块一一对应

每个 `.phx` 文件定义一个模块。模块名是文件相对项目根目录的路径，去掉 `.phx` 扩展名：

```text
project/
  Main.phx
  util/
    Math.phx
```

这里 `util/Math.phx` 定义的模块名为 `util/Math`。同一目录下的模块可以通过短模块名互相引用，也可以循环引用。跨目录导入必须显式声明：

```phyx
use Math = util/Math

pub fn main() i32 {
  return Math.twice(21)
}
```

只有 `pub` 条目对其他模块可见。模块依赖图由 `use` 边与同目录引用共同组成，`phx deps` 会报告该图。Phyx 没有包级可见性。

## 参数化模块

参数化模块是一个文件，其首个条目为不带花括号的 `module Name(params)`，文件其余部分即模板主体。每个带实参的 `use` 都会实例化一份独立副本：

```phyx
// Stack.phx
module Stack(T: type, N: i32)

pub struct Box { data: [N]T, len: i32 }

pub fn make() Box { return Box{data: [0; N], len: 0} }
```

```phyx
use Ints = Stack(i32, 16)
use Floats = Stack(f32, 8)
```

Phyx 没有函数级泛型，也不进行类型参数推断。标准库中的 `Result`、`IntMap` 和 `StrMap` 使用这一机制。

## 标准库

工具链在 `lang/compiler/std/` 中随附以下模块：

| 模块 | 功能 |
| --- | --- |
| `Text` | 拥有型 UTF-8 文本（`[*]u8`）：拼接、比较、校验、整数解析与格式化、切分与查找 |
| `Result` | 参数化 `Result(T, E)` 与 `try` |
| `IntMap`、`StrMap` | 线性探测哈希表，显式容量管理，确定性哈希 |
| `Json` | 扁平 token 数组 JSON 解析器，带深度与 token 数上限；提供字段与整数读取辅助函数 |
| `Bytes` | 小端与大端整数、LEB128、十六进制 |
| `Blake2s`、`Sha256` | 密码学哈希函数 |

`Bytes` 与 `Json` 依赖 `Text`；其余 `std/` 模块是自包含的。依赖关系与 API 摘要见下图。

![标准库与可选 root module 的 UML component dependency 图](../assets/diagrams/12-standard-library-and-optional-libraries.zh.svg)

*图 12. `std/` 模块及其实际依赖，以及可选的 `Int64.phx` 与 `Float64.phx` root module。*

`Float64.phx` 与 `Int64.phx` 提供 `f64` 与 64 位整数运算，属于 root module：复制到项目根目录并保持文件名不变。编译器会把 `i64`、`u64`、`f64` 运算符展开为对这些模块的调用。

0.1.0 版本没有包管理器，也没有自动的标准库搜索路径。要在项目中使用标准库，请把需要的模块（位于 `std/` 目录）复制到项目根目录，再按 `use Text = std/Text` 导入。编译器及其测试套件也采用同样做法。项目清单可以为每个依赖目录锁定哈希：

```json
{
  "deps": { "std": "blake2s:…" }
}
```

`phx lock` 会写回这些哈希。构建过程不会下载任何内容；哈希不匹配时会拒绝构建，并同时报告两个哈希值。

## 项目中的测试

```phyx
test "twice" {
  assert(2 * 2 == 4)
}
```

测试块会编译为模块内名为 `test twice` 的导出函数，无参数。`phx test` 会编译并运行每个测试块。自举版 `phx` 默认使用内置解释器执行测试；传入 `--backend phyx` 或 `--backend rv32` 可切换到其他后端。

## 自举工作区

编译器本身就是一个 Phyx 项目。其根目录包含 `phx.json` 与 `phx.files`；后者列出 QEMU semihosting 环境下所需的文件（该环境无法列目录）。使用 `phx files <dir>` 可重新生成。

## 继续阅读

- [工具链](toolchain.md)：命令、宿主边界与项目清单。
- [架构图](architecture.md)：编译器与运行时结构。
- `lang/spec/modules.md`：模块的规范规则。
