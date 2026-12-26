// 语法高亮测试：用 vscode-textmate（VS Code 自己用的引擎）加载 syntaxes/phyx.tmLanguage.json。
//   npm test
// 1. 关键片段的 scope 断言；2. 仓库里全部 .phx 文件逐行着色后，语法状态不泄漏（字符串、块注释都正确结束）。
import { readFileSync, readdirSync, statSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';
import assert from 'node:assert/strict';
import tm from 'vscode-textmate';
import onig from 'vscode-oniguruma';

const require = createRequire(import.meta.url);
const here = dirname(fileURLToPath(import.meta.url));
const root = join(here, '..');

await onig.loadWASM(readFileSync(require.resolve('vscode-oniguruma/release/onig.wasm')).buffer);
const registry = new tm.Registry({
  onigLib: Promise.resolve({
    createOnigScanner: (p) => new onig.OnigScanner(p),
    createOnigString: (s) => new onig.OnigString(s),
  }),
  loadGrammar: async (scope) =>
    scope === 'source.phyx'
      ? tm.parseRawGrammar(
          readFileSync(join(root, 'syntaxes/phyx.tmLanguage.json'), 'utf8'),
          'phyx.tmLanguage.json',
        )
      : null,
});
const grammar = await registry.loadGrammar('source.phyx');
assert.ok(grammar, 'grammar loads');

/** 着色一段源码，返回 [{text, scopes}]（去掉最外层的 source.phyx）。 */
function tokenize(src) {
  const out = [];
  let stack = tm.INITIAL;
  for (const line of src.split('\n')) {
    const r = grammar.tokenizeLine(line, stack);
    for (const t of r.tokens)
      out.push({ text: line.slice(t.startIndex, t.endIndex), scopes: t.scopes.slice(1) });
    stack = r.ruleStack;
  }
  return { tokens: out, stack };
}

/** text 这一段的最内层 scope（第一次出现）。 */
function scopeOf(src, text) {
  const t = tokenize(src).tokens.find((x) => x.text === text);
  assert.ok(t, `token ${JSON.stringify(text)} not found in ${JSON.stringify(src)}`);
  return t.scopes.at(-1);
}

let n = 0;
const is = (src, text, scope) => {
  assert.equal(scopeOf(src, text), scope, `${JSON.stringify(text)} in ${JSON.stringify(src)}`);
  n++;
};

// 关键字（lexer.ts 的 KEYWORDS 全集）
for (const k of ['if', 'else', 'match', 'while', 'for', 'in', 'break', 'continue', 'return'])
  is(`${k} x`, k, 'keyword.control.phyx');
for (const k of ['let', 'var', 'const', 'struct', 'enum']) is(`${k} x`, k, 'storage.type.phyx');
is('fn x() {}', 'fn', 'storage.type.function.phyx');
is('pub fn f() {}', 'pub', 'storage.modifier.phyx');
is('pure fn f() {}', 'pure', 'storage.modifier.phyx');
is('extern fn f()', 'extern', 'storage.modifier.phyx');
is('f(mut v)', 'mut', 'storage.modifier.phyx');
is('x = true', 'true', 'constant.language.boolean.phyx');

// 声明里的名字
is('pub fn clamp(x: i32) i32 {', 'clamp', 'entity.name.function.phyx');
is('pub struct Doc { err: i32 }', 'Doc', 'entity.name.type.phyx');
is('pub enum R { Ok(T), Err(E) }', 'R', 'entity.name.type.phyx');
is('pub const LIMIT = 5', 'LIMIT', 'variable.other.constant.phyx');
is('module Result(T: type, E: type)', 'module', 'keyword.other.module.phyx');
is('module Result(T: type, E: type)', 'Result', 'entity.name.namespace.phyx');
is('use Vs = util/Stack(Vec.V, 4)', 'use', 'keyword.other.use.phyx');
is('use Vs = util/Stack(Vec.V, 4)', 'Vs', 'entity.name.namespace.phyx');
is('use Vs = util/Stack(Vec.V, 4)', 'util/Stack', 'entity.name.type.module.phyx');

// 上下文关键字：只有后面紧跟名字才算
is('let n = try parse(s)', 'try', 'keyword.other.phyx');
is('return Doc{err: err, toks: move toks}', 'move', 'keyword.other.phyx');
assert.notEqual(scopeOf('try(1)', 'try'), 'keyword.other.phyx');
n++;

// 类型、内置函数、调用
is('let a: i32 = 0', 'i32', 'support.type.primitive.phyx');
is('x: [*]u8', '[*]', 'storage.type.slice.phyx');
is('x: []u8', 'u8', 'support.type.primitive.phyx');
is('x = len(s)', 'len', 'support.function.builtin.phyx');
is('assert(x > 0, "bad")', 'assert', 'support.function.builtin.phyx');
is('vec.push(mut a, 1)', 'push', 'entity.name.function.call.phyx');
is('x = Vec.V { x: 0 }', 'Vec', 'entity.name.type.phyx');
is('return Ledger.BAD_ARG', 'BAD_ARG', 'variable.other.constant.phyx');
is('x: Result(T, E)', 'T', 'entity.name.type.phyx');

// 字面量
is('x = 42', '42', 'constant.numeric.integer.phyx');
is('x = 1_000', '1_000', 'constant.numeric.integer.phyx');
is('x = 0xFF_FF', '0xFF_FF', 'constant.numeric.hex.phyx');
is('x = 0b1010', '0b1010', 'constant.numeric.binary.phyx');
is('x = 3.25', '3.25', 'constant.numeric.float.phyx');
is('x = 1e-3', '1e-3', 'constant.numeric.float.phyx');
is('x = 2.5e3', '2.5e3', 'constant.numeric.float.phyx');
is("x = 'a'", "'a'", 'string.quoted.single.phyx');
is("x = 'α'", "'α'", 'string.quoted.single.phyx');
is("x = '\\n'", '\\n', 'constant.character.escape.phyx');
is("x = '\\u{3b1}'", '\\u{3b1}', 'constant.character.escape.phyx');
is('x = "a\\tb"', '\\t', 'constant.character.escape.phyx');
is('x = "αβγ"', '"', 'string.quoted.double.phyx');

// 运算符
is('for i in 0..n {', '..', 'keyword.operator.range.phyx');
is('for i in 0..=n {', '..=', 'keyword.operator.range.phyx');
is('Event.Key(c) => f(c)', '=>', 'keyword.operator.arrow.phyx');
is('x <<= 2', '<<=', 'keyword.operator.assignment.compound.phyx');
is('a && b', '&&', 'keyword.operator.logical.phyx');
is('a != b', '!=', 'keyword.operator.comparison.phyx');
is('a >> 2', '>>', 'keyword.operator.arithmetic.phyx');

// 注释
is('x = 1 // 注释 if while', '// 注释 if while', 'comment.line.double-slash.phyx');
{
  const { tokens, stack } = tokenize('a /* if\n while */ b');
  assert.ok(
    tokens.some((t) => t.text.includes('while') && t.scopes.at(-1) === 'comment.block.phyx'),
  );
  assert.equal(stack.depth, 1, 'block comment closed');
  n++;
}
// 字符串里的关键字和注释符号不再被当成代码
is('x = "if // while"', 'if // while', 'string.quoted.double.phyx');
// 字符串在行尾结束，不会漏到下一行
assert.equal(tokenize('x = "oops').stack.depth, 1);
n++;

// 全仓库的 .phx：着色后状态都回到最外层
// root = <repo>/editors/vscode；往上两级就是仓库根，lang/ 下是全部 Phyx 源码
const langDir = join(root, '..', '..', 'lang');
const walk = (d) =>
  readdirSync(d).flatMap((f) => {
    if (f === 'node_modules' || f.startsWith('.')) return [];
    const p = join(d, f);
    return statSync(p).isDirectory() ? walk(p) : f.endsWith('.phx') ? [p] : [];
  });
const files = walk(langDir);
assert.ok(files.length > 50, `found ${files.length} .phx files`);
let lines = 0;
for (const f of files) {
  const { stack } = tokenize(readFileSync(f, 'utf8'));
  assert.equal(stack.depth, 1, `${f}: grammar state leaked past end of file`);
  lines += readFileSync(f, 'utf8').split('\n').length;
}
console.log(
  `ok: ${n} scope assertions, ${files.length} .phx files (${lines} lines) tokenized without leaking state`,
);
