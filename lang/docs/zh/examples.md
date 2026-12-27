# 示例

这些程序位于 `lang/examples/`，由测试脚本运行。它们演示[内存模型](memory-model.md)与[编译器内部](compiler-internals.md)中的规则；系统视觉索引见[架构图](architecture.md)。

## 每个示例展示什么

| 示例 | 涉及的概念 |
| --- | --- |
| 你好 | `pure fn`、测试与可运行程序 |
| 值、切片与拥有型数组 | 值复制、slice view、`[*]T` 与编译器插入的释放 |
| 匹配枚举 | 枚举载荷与穷尽 `match` |
| 更多程序 | 一致性测试与编译器源码 |

## 你好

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

运行：

```sh
phx run lang/examples/hello
phx test lang/examples/hello
```

## 值、切片与拥有型数组

```phyx
pub pure fn sum(xs: []i32) i32 {
  var s = 0
  for x in xs { s += x }
  return s
}

pub fn main() i32 {
  var v: [*]i32 = []
  for i in 1..6 { vec.push(mut v, i) }
  return sum(v) * 2
}

test "dynamic array sum" {
  var v: [*]i32 = []
  for i in 1..6 { vec.push(mut v, i) }
  assert(sum(v) == 15)
}
```

`s` 是复制得到的。`a[1:4]` 之类的切片是视图。`[*]i32` 拥有自己的缓冲区，释放由编译器插入。

## 匹配枚举

```phyx
enum Shape { Circle(i32), Rect(i32, i32), Empty }

pure fn area(s: Shape) i32 {
  match s {
    Shape.Circle(r) => return r * r
    Shape.Rect(w, h) => return w * h
    Shape.Empty => return 0
  }
}

pub fn main() i32 {
  return area(Shape.Rect(3, 4))
}
```

## 更多程序

`lang/tests/` 下的一致性测试本身就是完整的小程序。`lang/compiler/` 中的编译器、标准库模块和各个后端也都用 Phyx 写成，适合作为阅读材料。

## 继续阅读

- [语言导览](language-tour.md)：这些程序背后的语言规则。
- [内存模型](memory-model.md)：所有权与布局。
- [验证与测试](verification.md)：这些示例如何被检查。
