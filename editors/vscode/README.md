# Phyx for VS Code

Syntax highlighting, bracket matching, auto-indentation, and comment shortcuts for
Phyx (`.phx`). There is no language server yet: no completion and no go-to-definition.

## Install

From the [Phyx releases page](https://github.com/yyun543/phyx-lang/releases), download
`phyx-<version>.vsix` and run:

```sh
code --install-extension phyx-0.1.0.vsix
```

Reload the window (`Developer: Reload Window`). Opening a `.phx` file should show
`Phyx` in the language-mode indicator.

To build the extension from this repository:

```sh
cd editors/vscode
npm install
npm run package          # writes ../../out/vsix/phyx-<version>.vsix
code --install-extension ../../out/vsix/phyx-0.1.0.vsix
```

## Debug

1. Open this directory (`editors/vscode`) in VS Code.
2. Press F5 and choose `Extension`. A host window opens with the extension loaded.
3. In the host window, open a `.phx` file, run `Developer: Inspect Editor Tokens and Scopes`,
   and click a token to see its scope.
4. After editing `syntaxes/phyx.tmLanguage.json`, run `Developer: Reload Window` in the host.

## Test

```sh
npm test
```

The test loads the grammar with `vscode-textmate` (the engine VS Code uses) and checks:

- 65 scope assertions: every keyword, literal form, operator, and declared name gets
  the expected scope.
- Every `.phx` file under `lang/` is tokenized line by line; the grammar state must
  return to the outermost level at the end of each file, so strings and block
  comments do not leak.

## Highlighting rules

The lexical rules follow the Phyx lexer (`lang/compiler/syntax/Lex.phx`):

| Construct | Scope |
| --- | --- |
| `if else match while for in break continue return` | `keyword.control` |
| `fn let var const struct enum` | `storage.type` |
| `pub pure extern mut` | `storage.modifier` |
| `true false` | `constant.language.boolean` |
| `module`, `use` | recognized at the start of a line; context words, not keywords |
| `try`, `move` | recognized only when followed by a name |
| `i8 … u64 f32 f64 bool char str int usize` | `support.type.primitive` |
| `len trap assert` | `support.function.builtin` |
| decimal, `0x`, `0b`, optional `_`; float; char `'a'` | `constant.numeric` / `string.quoted.single` |
| strings and escapes `\n \t \r \0 \\ \' \" \u{…}` | `string.quoted.double`, `constant.character.escape` |
| `//` and `/* */` (not nested, like the lexer) | `comment` |

Known trade-off: an all-uppercase name of at least two characters (`BAD_ARG`) is
colored as a constant, and a single uppercase letter (`T`, `V`) as a type. Phyx does
not enforce this convention, so code that ignores it is colored imprecisely.
