# 语言导览

本页介绍大多数 Phyx 程序会用到的内容。它是导览，而不是完整语法：规范性规则见 `lang/spec/`，所有权模型见[内存模型](memory-model.md)，系统视图见[架构图](architecture.md)。

## 心智模型

- 值会复制；`mut` 参数只借用调用者的变量一次调用。
- `[]T` 与 `str` 是调用内的视图，不能保存或返回。
- `[*]T` 只有一个 owner；用 `move` 转移，用 `vec.copy` 复制。
- `pure fn` 检查效果；`par` 是确定性、按下标驱动的。
- 错误通过 `Result` 与 `try` 处理；测试就是普通的 `test` 块。

## 标量类型

`i8 i16 i32 i64 u8 u16 u32 u64 bool char f32`，另外 `int` 是 `i32` 的别名，`usize` 是 `u32` 的别名。`f64` 及 64 位整数运算由库模块提供（`Float64.phx` 与 `Int64.phx`）。

整数运算在溢出时回绕。`>>` 对有符号类型执行算术右移，对无符号类型执行逻辑右移。整数与浮点数不能混合运算，必须显式转换：`f32(x)` 或 `i32(x)`。`i32(f32)` 采用饱和转换，NaN 会转换为 0。

## 声明

```phyx
const LIMIT: i32 = 100
var counter: u32 = 0

struct Point { x: f32, y: f32 }

enum Shape {
  Circle(f32),
  Rect(f32, f32),
  Empty
}

pub pure fn area(s: Shape) f32 {
  match s {
    Shape.Circle(r) => return 3.14159 * r * r
    Shape.Rect(w, h) => return w * h
    Shape.Empty => return 0.0
  }
}
```

- `let` 绑定不可变，`var` 绑定可变。
- `let` 与 `var` 都必须提供初值。
- 定长数组类型写作 `[N]T`，长度在前；重复字面量写作 `[0; 64]`。
- 切片 `[]T` 与字符串 `str` 是视图，只能作为参数和实参，不能存入变量或字段，也不能作为返回值。
- 枚举可以携带数据。`match` 必须穷尽，并支持 `_`、`a | b` 以及整数范围 `lo..=hi`。

## 函数

```phyx
fn scale(mut v: Point, k: f32) {
  v.x *= k
  v.y *= k
}

var p = Point{x: 1.0, y: 2.0}
scale(mut p, 3.0)
```

参数默认只读。`mut` 参数授予函数写调用者变量的权限；调用处同样标注 `mut`，使修改意图清晰可见。

`pure fn` 由编译器检查：函数不能读写模块变量，不能调用 `extern fn`，也不能调用非纯函数。纯函数允许使用 `mut` 参数，因为它只修改通过参数显式传入的值，不读写模块级可变状态，也不访问外部环境。

函数值的类型为 `fn(T) R`，只能引用顶层 `pure fn`，不能捕获局部变量。

## 控制流

```phyx
if x > 0 {
  ...
} else if x == 0 {
  ...
} else {
  ...
}

while x < 10 { x += 1 }

for i in 0..10 { ... }          // i = 0, 1, ..., 9
for x in xs { ... }             // 数组、切片或 [*]T 的元素
for c in "héllo" { ... }        // Unicode 标量值
```

`if` 与 `match` 是语句，不是表达式。循环中可以使用 `break` 与 `continue`。`match` 的每个分支可以是代码块或单条语句。

## 运算符

Phyx 采用五级优先级，结构上与 Go 一致：

| 级别 | 运算符 |
| --- | --- |
| 5 | `*` `/` `%` `<<` `>>` `&` |
| 4 | `+` `-` `|` `^` |
| 3 | `==` `!=` `<` `<=` `>` `>=`（不可连写） |
| 2 | `&&` |
| 1 | `||` |

因此 `x & 1 == 0` 等价于 `(x & 1) == 0`。比较运算不能连写：`1 < x < 3` 是编译错误。`^` 是按位异或。

## 字符串与文本

`str` 是 UTF-8 视图：`"héllo"` 的字节长度为 6，下标访问返回单个字节，`for c in s` 按 Unicode 标量值迭代并产生 `char`。可变的拥有型文本是 `[*]u8`；`vec.copy("abc")` 会生成一份。标准库的 `Text` 模块提供拼接、比较、校验、解析和格式化功能。

## 动态数组

```phyx
var v: [*]i32 = []
vec.push(mut v, 42)
let x = vec.pop(mut v)
let w = vec.copy(v)
```

`[*]T` 只有一个 owner，释放由编译器自动插入。复制必须显式调用 `vec.copy`；所有权转移使用 `move x`。状态机与 decision table 见[内存模型](memory-model.md)与[图 05](architecture.md)。

## 并行制表与 `par`

```phyx
let squares = par i in 0..8 { i * i }
```

结果类型为 `[8]i32`，第 `i` 个元素等于表达式在 `i` 处的值。区间上下界必须是编译期常量，循环体按纯函数检查。当前实现串行求值 `par`；规范要求结果与求值顺序无关。

## 错误处理

Phyx 没有异常。`Result(T, E)` 是参数化模块，`try` 负责把错误返回给调用者：

```phyx
use Num = std/Result(i32, i32)

fn half(n: i32) Num.R {
  if n % 2 != 0 { return Num.R.Err(1) }
  return Num.R.Ok(n / 2)
}

fn quarter(n: i32) Num.R {
  let h = try half(n)
  return Num.R.Ok(h / 2)
}
```

## 测试

`test "name" { ... }` 块用于定义测试。`assert` 失败会触发 `unreachable` `trap`。只有在工具链被要求运行测试时，测试块才会被编译。

## 继续阅读

- [内存模型](memory-model.md)：所有权、独占访问、纯函数与布局
- [模块与标准库](modules-and-stdlib.md)：项目与可复用模块
- [工具链](toolchain.md)：命令与后端
- [架构图](architecture.md)：14 张图
