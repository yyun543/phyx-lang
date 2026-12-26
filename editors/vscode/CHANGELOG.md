# Change Log

## 0.1.0

- Syntax highlighting for Phyx (`.phx`): every keyword, literal form, operator,
  declared name, and `module`/`use` line, following the Phyx lexer.
- Bracket matching and auto-closing, comment shortcuts for `//` and `/* */`, and
  indentation rules.
- Grammar tests with `vscode-textmate` (`npm test`); all `.phx` files under
  `lang/` are tokenized to check for leaking state.
- One-color Phyx icon and English documentation.
