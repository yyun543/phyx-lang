# 快速上手

Phyx 以原生自举二进制发布，支持 macOS 与 Linux（x86-64、arm64）。本页从安装走到一个经过检查与测试的程序。这些命令背后的系统视图见[架构图](architecture.md)与[图 01](architecture.md)。

## 安装

1. 从[下载页](https://phyx-lang.com/downloads/)下载对应平台的压缩包：
   `phyx-aarch64-macos.tar.gz`、`phyx-x86_64-macos.tar.gz`、
   `phyx-aarch64-linux.tar.gz` 或 `phyx-x86_64-linux.tar.gz`。
2. 使用 `SHA256SUMS` 校验压缩包的 SHA-256。
3. 解压并将 `phx` 放入 `PATH`。

```sh
tar xzf phyx-aarch64-macos.tar.gz
install -m 755 phx ~/.local/bin/phx
phx --help
```

也可以使用安装脚本，一步完成下载、校验和安装：

```sh
curl -fsSL https://phyx-lang.com/install.sh | sh
```

为 `.phx` 文件提供语法高亮的 VS Code 扩展以 `.vsix` 文件形式在同一页面提供。

## 第一个 Phyx 程序

一个 Phyx 项目就是一个由 `.phx` 文件组成的目录。创建 `Main.phx`：

```phyx
// hello, world: the same value on every backend.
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
```

然后运行：

```sh
phx check .
phx run . --entry Main.main
phx test .
```

程序返回 `1160`：`checksum` 对 `"hello, world"` 的 Unicode 标量值求和，并标记为 `pure fn`，由编译器验证结果只依赖输入。Phyx 没有隐式 I/O，与外部世界交互使用显式的宿主边界调用。`phx test` 运行示例中的测试块，报告 `1 passed, 0 failed`。

## 一个完整的入门程序

```phyx
pub pure fn sum(xs: []i32) i32 {
  var s = 0
  for x in xs { s += x }
  return s
}

pub fn main() i32 {
  let a = [1, 2, 3, 4]
  return sum(a[1:3])
}
```

`sum` 接收切片视图 `[]i32`；`a[1:3]` 是元素 1 和 2 的视图。`pure fn` 告诉编译器验证该函数只依赖其输入。

测试可以写在同一文件，也可以写在另一个 `.phx` 文件中：

```phyx
test "sum of a slice" {
  let a = [1, 2, 3, 4]
  assert(sum(a[1:3]) == 5)
}
```

`assert` 断言失败会触发 `trap`；`assert(cond, "message")` 会为失败报告附加说明。

## 编译到目标平台

```sh
phx build . -o app.wasm                                    # Wasm 模块
phx build . --target x86_64-macos --entry Main.main -o app
phx build . --target rv32 --entry Main.main --ram 16 -o app.bin
```

完整的目标列表、镜像容器以及裸机镜像的运行方式见[目标平台与自举](targets.md)。

## 项目清单

项目根目录下可选的 `phx.json` 用于设置默认入口、栈大小与堆上限：

```json
{
  "entry": "Main.main",
  "stackBytes": 65536,
  "maxPages": 256
}
```

配置 `entry` 后，执行 `phx run .` 时可省略 `--entry`。

## 继续阅读

- [语言导览](language-tour.md)：类型、控制流与模式匹配
- [内存模型](memory-model.md)：值语义、`move` 与 `[*]T`
- [模块与标准库](modules-and-stdlib.md)：项目组织与可复用代码
- [工具链](toolchain.md)：命令、后端与诊断
- [架构图](architecture.md)：全部 14 张图
