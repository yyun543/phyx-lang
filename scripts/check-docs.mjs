// Check that every user document exists in both languages and that the
// specification files are present. Documentation is website tooling; this
// script is not needed to use Phyx.
import { existsSync, readFileSync, readdirSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const root = join(here, '..');
const en = join(root, 'lang', 'docs', 'en');
const zh = join(root, 'lang', 'docs', 'zh');

let failed = 0;

const enFiles = readdirSync(en).filter((f) => f.endsWith('.md')).sort();
const zhFiles = readdirSync(zh).filter((f) => f.endsWith('.md')).sort();

const missingZh = enFiles.filter((f) => !zhFiles.includes(f));
const missingEn = zhFiles.filter((f) => !enFiles.includes(f));
for (const f of missingZh) {
  console.error(`missing Chinese document: lang/docs/zh/${f}`);
  failed += 1;
}
for (const f of missingEn) {
  console.error(`missing English document: lang/docs/en/${f}`);
  failed += 1;
}


// Every local image link must resolve from the Markdown file. This catches
// diagrams that were added to the prose but not copied into docs/assets.
function checkImages() {
  const image = /!\[[^\]]*\]\(([^)\s]+)(?:\s+"[^"]*")?\)/g;
  for (const dir of [en, zh]) {
    for (const name of readdirSync(dir).filter((f) => f.endsWith('.md'))) {
      const file = join(dir, name);
      const text = readFileSync(file, 'utf8');
      let match;
      while ((match = image.exec(text)) !== null) {
        const target = match[1];
        if (/^(https?:|\/|#)/.test(target)) continue;
        const local = resolve(dirname(file), target);
        if (!existsSync(local)) {
          console.error(`missing image: ${file} -> ${target}`);
          failed += 1;
        }
      }
    }
  }
}

const spec = [
  'README.md',
  'lexical.md',
  'grammar.md',
  'types.md',
  'semantics.md',
  'memory.md',
  'modules.md',
  'abi.md',
  'toolchain.md',
  'conformance.md',
];
for (const f of spec) {
  if (!existsSync(join(root, 'lang', 'spec', f))) {
    console.error(`missing specification file: lang/spec/${f}`);
    failed += 1;
  }
}

const formalFiles = [
  'README.md',
  'obligations.md',
  'semantics/README.md',
  'proofs/README.md',
  'translation/README.md',
];
for (const f of formalFiles) {
  if (!existsSync(join(root, 'lang', 'formal', f))) {
    console.error(`missing formal verification file: lang/formal/${f}`);
    failed += 1;
  }
}

const rejectDir = join(root, 'lang', 'tests-reject');
if (!existsSync(rejectDir)) {
  console.error('missing negative test directory: lang/tests-reject');
  failed += 1;
} else {
  for (const entry of readdirSync(rejectDir, { withFileTypes: true })) {
    if (!entry.isDirectory()) continue;
    const dir = join(rejectDir, entry.name);
    if (!existsSync(join(dir, 'Main.phx')) || !existsSync(join(dir, 'expect.txt'))) {
      console.error(`reject case ${entry.name} needs Main.phx and expect.txt`);
      failed += 1;
    }
  }
}

checkImages();

const rootFiles = [
  'README.md',
  'README.zh-CN.md',
  'LICENSE',
  'CONTRIBUTING.md',
  'CODE_OF_CONDUCT.md',
  'SECURITY.md',
  'GOVERNANCE.md',
  'SUPPORT.md',
  'CHANGELOG.md',
];
for (const f of rootFiles) {
  if (!existsSync(join(root, f))) {
    console.error(`missing project file: ${f}`);
    failed += 1;
  }
}

// lang/ is language code plus docs/spec/manifests: no JS/TS sources.
function walk(dir) {
  const out = [];
  for (const name of readdirSync(dir, { withFileTypes: true })) {
    const p = join(dir, name.name);
    if (name.isDirectory()) out.push(...walk(p));
    else out.push(p);
  }
  return out;
}
const langFiles = walk(join(root, 'lang'));
const forbidden = langFiles.filter((p) => /\.(ts|tsx|js|jsx|mjs|cjs)$/.test(p));
for (const p of forbidden) {
  console.error(`JavaScript/TypeScript file in lang/: ${p}`);
  failed += 1;
}

// The language tree must not reference an external (non-self-hosted)
// implementation or its historical filesystem layout.
const banned = /(stage0|TypeScript|tests\/sequel|src\/sequel|sequel\/projects|book repository)/;
for (const p of langFiles) {
  if (!/\.(md|phx|json|files|txt)$/.test(p)) continue;
  const text = readFileSync(p, 'utf8');
  if (banned.test(text)) {
    console.error(`external implementation reference in lang/: ${p}`);
    failed += 1;
  }
}

if (failed > 0) {
  console.error(`${failed} documentation check(s) failed`);
  process.exit(1);
}
console.log(`docs ok: ${enFiles.length} English documents, ${zhFiles.length} Chinese documents, ${spec.length} spec files, ${formalFiles.length} formal files`);
