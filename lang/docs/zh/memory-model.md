# 内存模型

Phyx 既不需要垃圾回收器（GC），也没有生命周期参数或借用检查器，却能提供内存安全。这个模型有三条规则：

1. **值会复制**：赋值和非 `mut` 传参采用值语义。
2. **引用只在一次调用内有效**：`mut` 参数、`[]T`、`str` 不能保存、返回或被捕获。
3. **`[*]T` 只有一个 owner**：所有权通过 `move` 显式转移，通过 `vec.copy` 显式复制，由编译器插入释放。

独占访问与纯函数检查发生在调用点和函数体内部。下面的图概括这些检查和运行时的字节级布局。

## 所有权与访问规则概览

![所有权、独占访问与纯函数的状态机与 decision table](../assets/diagrams/05-checker-ownership-exclusive-access-and-pure-functions.zh.svg)

*图 05. `[*]T` 的所有权在 `Owned` 与 `Moved` 之间转移，通过重新赋值回到 `Owned`，并在覆盖或作用域退出时释放。decision table 给出独占访问与纯函数的规则。*

本页余下部分展开这些规则。相关实现位于 `sema/Flow.phx`、`sema/CheckCall.phx`、`sema/CheckStmt.phx` 与 `sema/State.phx`。

## 值会复制

结构体、枚举和定长数组都采用值语义：

```phyx
var a = [1, 2, 3]
var b = a
b[0] = 9
// a[0] 仍然是 1
```

赋值会复制，非 `mut` 传参会复制，结果或临时值也是值。因此值可以缓存、保存和传递，无需额外协调。Phyx 没有指针类型，也没有 `null` 值。

## 引用仅在调用内有效

`mut` 参数只在本次调用期间借用调用者的变量；切片 `[]T` 和字符串 `str` 是 `(address, length)` 视图。它们都不能存入字段或局部变量，不能作为返回值，也不能被函数值捕获。

因此引用不会比创建它的调用活得更久，调用者也一定比被调用者活得久。悬空引用不可能出现，这正是 Phyx 不需要生命周期标注和借用检查器的原因。

## 独占访问

同一次调用可以接收多个指向调用者内存的实参。独占访问规则要求：`mut` 实参不得与任何其他按地址传递的实参形成别名（alias）或发生重叠（overlap）。同一份数据在同一时刻只能暴露给一个写入者。

是否重叠由访问路径决定：

- `v.x` 与 `v.y` 互不重叠；
- `a[0]` 与 `a[1]` 互不重叠；
- `a[i]` 与 `a[j]` 视为可能重叠（`STEP_ANY`）。

只读标量实参在调用前会被复制，不参与这项检查，因此 `scale(mut v, v.x)` 合法。模块变量按地址传入函数时，编译器会检查调用图，拒绝任何在该地址仍有效期间按名称访问此变量的被调用者。

## 拥有型动态数组 `[*]T`

```phyx
var v: [*]i32 = []
vec.push(mut v, 42)
let x = vec.pop(mut v)
let w = vec.copy(v)
```

`[*]T` 拥有自己的 buffer。用 `let b = a` 把一个 `[*]T` 赋给另一个变量会被拒绝，因为那会产生两个 owner。所有权可以通过 `move` 显式转移：

```phyx
var a: [*]i32 = []
vec.push(mut a, 1)
let b = move a
// 此后不能再使用 a
```

编译器会在变量被覆盖时以及函数退出时插入释放操作；`return v` 会把所有权移交给调用者。`vec.push` 可能重新分配 buffer，但任何已保存的引用都无法观察到这次搬移。

`[*]T` 可以出现在结构体字段、数组元素、枚举载荷以及另一个 `[*]T` 的元素中；不能用作模块变量或常量，也不允许通过 `[*]` 形成递归类型。树结构应表示为“节点数组 + 整数下标”：下标访问受边界检查保护，因此错误的下标只会导致逻辑错误，不会破坏内存安全。

对 `[*]T` 执行 `let`、赋值或 `return` 时，右侧必须是函数调用、`vec.copy(...)`、`[]` 或 `move x`。

## IR、内存布局与 ABI

![字节级内存布局与 ABI word layout](../assets/diagrams/06-ir-memory-layout-and-abi.zh.svg)

*图 06. 线性内存分区、byte cell 形式的类型布局，以及一次调用的 Wasm ABI word layout。完整边界为：`[0, 8)` unused；`[8, strBase)` data；`[strBase, dataEnd)` strings；`[dataEnd, stackTop)` stack；`[stackTop, stackTop + 128)` 32 个 free-list head；heap buffer 从 `stackTop + 128` 开始。*

在栈帧中，`[*]T` 值是一个 12 字节 header：buffer 地址、count 和 size class。buffer 本身位于 heap。`[]T` 或 `str` 是两个 word：address 和 length。结构体和定长数组按字段/元素顺序排列，4 字节对齐。ABI 按值传递 scalar，按地址传递 aggregate 和 `mut` scalar，把 slice/string 作为两个 word 传递，并通过隐藏的 result pointer 返回 aggregate。

## 栈与堆

- 栈区大小在编译期确定（默认为 64 KiB）。大于整个栈区的栈帧会在编译期被拒绝；运行期发生栈溢出则触发 `trap`。
- 堆只用于 `[*]T`，按需增长，上限为 `maxPages`（默认 256 页，每页 64 KiB，共 16 MiB）。超出上限会触发 `trap`。
- 针对过大栈帧的诊断会同时给出所需大小和栈区大小，并建议缩小数组、改用堆上的 `[*]T`，或调大 `stackBytes`。

## 提供的保证

Phyx 程序不会出现越界访问、悬空引用、未初始化值、空指针、释放后使用、重复释放或类型混淆。这里没有 GC 停顿、手动 `free`、借用检查器或生命周期语法。编译器和运行时属于可信计算基（TCB）；这些保证的边界见安全策略。

## 继续阅读

- [编译器内部](compiler-internals.md)：`Flow`、`CheckCall` 与 `State` 如何实现这些检查。
- [目标平台与自举](targets.md)：栈与堆如何放入镜像容器。
- [验证与测试](verification.md)：这些规则对应的 obligation 与测试。
