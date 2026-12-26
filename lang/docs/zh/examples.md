# 示例

这些程序位于 `lang/examples/`，由测试脚本运行。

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
