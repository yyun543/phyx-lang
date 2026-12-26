# Grammar

This is a compact grammar of Phyx. It is intended to describe the shape of programs, not to replace the compiler. `{}` groups, `[]` is
optional, `*` repeats zero or more times, `|` is an alternative. Identifiers,
literals, and operators are as in [lexical.md](lexical.md).

## Modules

```text
module      = item*
item        = declaration | function | test
declaration = ["pub"] "const" name ":" type "=" expr
            | ["pub"] "var" name ":" type "=" expr
            | ["pub"] "struct" name "{" [field ("," field)* [","]] "}"
            | ["pub"] "enum" name "{" [variant ("," variant)* [","]] "}"
            | "use" [name "="] path ["(" typeOrConst ("," typeOrConst)* ")"]
function    = ["pub"] ["pure"] "fn" name "(" [param ("," param)*] ")" [type] block
param       = ["mut"] name ":" type
field       = name ":" type
variant     = name ["(" type ("," type)* ")"]
test        = "test" string block
```

`extern` functions are declared with `extern fn name(params) [type]` and have
no body; they become host imports. A parameterized module is a file whose first
item is `module M(T: type, N: i32)` **with no braces**; the rest of the file is
its body, and `use X = M(i32, 16)` in another file instantiates it. Module and
item names are compared bytewise.

## Types

```text
type     = name | path "." name        // scalar, struct, enum, module member
         | "[" expr "]" type           // fixed-size array [N]T
         | "[]" type                   // slice view, parameters only
         | "str"                        // UTF-8 view, parameters only
         | "[*]" type                  // owned dynamic array
         | "fn" "(" [type ("," type)*] ")" [type]   // pure function value
```

`[N]T` is written with the length before the element type. Rust-style
`[T; N]` and `T[N]` are rejected with a message saying to write `[N]T`.

## Statements

```text
block     = "{" statement* "}"
statement = "let" name [":" type] "=" expr
          | "var" name [":" type] "=" expr
          | lvalue assignOp expr
          | expr
          | "if" expr block ["else" (block | ifStmt)]
          | "while" expr block
          | "for" name "in" expr (".." expr)? block   // index range or iteration
          | "match" expr "{" arm* "}"
          | "return" [expr]
          | "break" | "continue"
          | block
arm       = pattern "=>" (block | statement)
pattern   = "_" | literal | name | path ["(" pattern ("," pattern)* ")"]
          | pattern "|" pattern | literal "..=" literal
```

`if` and `match` are statements, not expressions. `for i in lo..hi` iterates
integers from `lo` inclusive to `hi` exclusive; `for x in xs` iterates the
elements of an array, slice, `str` (yielding `char`), or `[*]T`. `let` and `var`
declarations require an initializer. `let` bindings are immutable; `var`
bindings are mutable.

Assignments are `=`, `+=`, `-=`, `*=`, `/=`, `%=`, `&=`, `|=`, `^=`, `<<=`,
`>>=`. The compound forms evaluate the left location once. Assignment computes
the left-hand location (including index checks) before evaluating the right.

## Expressions

```text
expr     = or
or       = and ("||" and)*
and      = cmp ("&&" cmp)*
cmp      = sum (cmpOp sum)?            // comparisons do not chain
sum      = product (("+" | "-" | "|" | "^") product)*
product  = unary (("*" | "/" | "%" | "<<" | ">>" | "&") unary)*
unary    = ("-" | "!") unary | postfix
postfix  = primary ( "." name | "[" index "]" | args )*
index    = expr | expr ":" expr        // slice a[lo:hi]
args     = "(" [arg ("," arg)*] ")"
arg      = expr | ["mut"] lvalue
primary  = literal | name | path | "(" expr ")"
         | "[" expr ("," expr)* "]" | "[" expr ";" expr "]"   // array literal / repeat
         | path "{" [fieldInit ("," fieldInit)* [","]] "}"     // struct literal
         | "par" name "in" expr ".." expr "{" expr "}"
         | "try" expr
```

Function calls take a receiver-less module path (`Mod.fn(...)`) or a function
value. `mut` is written at the call site for `mut` parameters.

`par i in lo..hi { expr }` is a tabulation expression: `lo` and `hi` must be
compile-time constants, the body is checked as pure, and the result is a
`[hi-lo]T` array whose element `i` is the body evaluated with `i`. Evaluation
order is unobservable; the current implementation evaluates serially.

`try expr` evaluates an expression of `Result(T, E)` type; on failure it
returns the error from the enclosing function with the same error type.

## Operator precedence

From tightest to loosest:

| Level | Operators |
| --- | --- |
| 5 | `*` `/` `%` `<<` `>>` `&` |
| 4 | `+` `-` `|` `^` |
| 3 | `==` `!=` `<` `<=` `>` `>=` (non-chaining) |
| 2 | `&&` |
| 1 | `||` |

Unary `-` and `!` bind tighter than all binary operators; postfix `.`, `[]`,
and calls bind tightest. `^` is bitwise xor, not exponentiation. Integer and
floating-point operands do not mix; convert explicitly (`f32(x)`, `i32(x)`).
Integer arithmetic wraps; `>>` is arithmetic on signed types and logical on
unsigned types. Converting `f32` to an integer saturates (NaN becomes 0) and
does not trap. `f32.bits(x)` and `f32.from_bits(u)` access the bit pattern.
