# Lexical structure

## Source files

- A source file is a sequence of UTF-8 bytes and normally has the extension
  `.phx`. Invalid UTF-8 is a diagnostic where the text is parsed as UTF-8
  (string literals, comments, identifiers may be checked by the lexer).
- Line endings LF and CRLF are accepted. A BOM is not part of the language.
- A file is one module. Its module name is its path relative to the project
  root without the `.phx` extension, using `/` separators.

## White space and comments

White space separates tokens. Two comment forms exist:

```phyx
// line comment
/* block comment, not nested */
```

A block comment ends at the first `*/`. Comments and line endings are white
space for token separation, but a line ending also terminates a statement
(see [grammar.md](grammar.md)).

## Identifiers and keywords

An identifier starts with an ASCII letter or `_` and continues with ASCII
letters, digits, or `_`.

The 21 reserved keywords are:

```text
break  const  continue  else  enum  extern  false  fn  for  if  in
let  match  mut  pub  pure  return  struct  true  var  while
```

`par`, `try`, `move`, `test`, `module`, `use`, `len`, `trap`, and `assert` are
contextual: they are recognized by their syntactic position or shape, and are
ordinary identifiers elsewhere.

Field names may not be keywords; the compiler accepts their use and suggests
the conventional prefix (`isMut`, `isPub`, `isPure`, `isExtern`, `ty`).

## Literals

- **Integers.** Decimal `123`, hexadecimal `0x7b`, binary `0b1111011`, with
  optional `_` separators. A literal is typed by its context; without a type
  context its type is `i32` and it must fit. The lexer accepts up to 64-bit
  integer literals; `i64`/`u64` literals follow the range rules in
  [types.md](types.md).
- **Floats.** Decimal floating-point literals with a fraction and/or exponent
  denote `f32` (for example `1.5`, `1e9`). Rounding is round-to-nearest,
  ties-to-even; NaN is canonicalized to bit pattern `0x7fc00000`.
- **Characters.** `'a'` is a `char` (a Unicode scalar value). Escapes are
  shared with strings.
- **Strings.** `"..."` is a `str` (a view of UTF-8 bytes in the data segment).
  Escapes: `\n \t \r \0 \\ \' \"` and `\u{...}`. A string's `len` is its byte
  length; indexing yields a byte; `for c in s` yields `char` codepoints.
- **Booleans.** `true` and `false` have type `bool`.

## Operators and punctuation

```text
+  -  *  /  %  <<  >>  &  |  ^  !
==  !=  <  <=  >  >=  &&  ||
=  +=  -=  *=  /=  %=  &=  |=  ^=  <<=  >>=
(  )  [  ]  {  }  ,  .  :  :.  ..  ..=  =>  ;  _
```

`..` is exclusive, `..=` inclusive; `:` separates a slice low bound from a
high bound or a type annotation; `=>` introduces a `match` arm.

## Automatic separators

A line ending ends a statement unless the next line continues the expression.
A leading binary operator on the next line does **not** continue the previous
line (write it at the end of the line instead). An explicit `;` also separates
statements. The formatter never adds, removes, or moves line breaks because
they decide where separators go.
