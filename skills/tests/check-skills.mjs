// Validate the official Phyx skill: structure, frontmatter, links, key facts,
// and all runnable examples. Run with a self-hosted phx binary:
//
//   node skills/tests/check-skills.mjs out/phx-x86_64-macos
import { spawnSync } from 'node:child_process';
import {
  cpSync,
  existsSync,
  mkdtempSync,
  readFileSync,
  readdirSync,
  rmSync,
} from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const root = resolve(here, '..', '..');
const skillDir = join(root, 'skills', 'phyx');
const errors = [];

function fail() {
  for (const error of errors) console.error(`FAIL ${error}`);
  process.exit(1);
}

const check = (ok, message) => {
  if (!ok) errors.push(message);
};
const read = (path) => readFileSync(path, 'utf8');

// --- locate phx -----------------------------------------------------------
let phx = process.argv[2] || process.env.PHX;
if (!phx) {
  for (const target of ['x86_64-macos', 'aarch64-macos', 'x86_64-linux', 'aarch64-linux']) {
    const candidate = join(root, 'out', `phx-${target}`);
    if (existsSync(candidate)) {
      phx = candidate;
      break;
    }
  }
}
check(Boolean(phx) && existsSync(phx), 'phx binary not found (pass its path as the first argument)');
if (errors.length > 0) fail();
phx = resolve(phx);

const run = (args, cwd = root) =>
  spawnSync(phx, args, { cwd, encoding: 'utf8', maxBuffer: 1 << 26 });
const expectOk = (label, result) => {
  check(
    result.status === 0,
    `${label} failed (exit ${result.status}):\n${(result.stderr || result.stdout || '').trim()}`,
  );
};

// --- structure ------------------------------------------------------------
const required = [
  'SKILL.md',
  'references/language.md',
  'references/memory-and-ownership.md',
  'references/standard-library.md',
  'references/toolchain-and-targets.md',
  'references/compiler-development.md',
  'references/testing-and-verification.md',
  'references/applications-and-systems.md',
  'references/troubleshooting.md',
  'examples/phx.json',
  'examples/hello.phx',
  'examples/memory.phx',
  'examples/patterns.phx',
  'examples/concurrency.phx',
  'examples/Cell.phx',
  'examples/generics.phx',
  'examples-std/Main.phx',
  'examples-optional/Main.phx',
];
for (const rel of required) {
  check(existsSync(join(skillDir, rel)), `missing skill file: skills/phyx/${rel}`);
}
check(existsSync(join(root, 'skills', 'README.md')), 'missing skills/README.md');
if (errors.length > 0) fail();

// --- frontmatter and required content ------------------------------------
const skill = read(join(skillDir, 'SKILL.md'));
const fm = /^---\n([\s\S]*?)\n---\n/.exec(skill);
check(Boolean(fm), 'SKILL.md must start with YAML frontmatter');
if (fm) {
  const meta = fm[1];
  check(/^name:\s*phyx\s*$/m.test(meta), 'frontmatter must declare name: phyx');
  const desc = /^description:[\s\S]*?(?=\nlicense:)/m.exec(meta);
  check(Boolean(desc && desc[0].trim().length >= 80), 'frontmatter description is missing or too short');
  check(/^license:\s*MIT\s*$/m.test(meta), 'frontmatter should declare license: MIT');
}
for (const heading of [
  '## When to use',
  '## Routing',
  '## Operating principles',
  '## Verification gates',
  '## Final checklist',
]) {
  check(skill.includes(heading), `SKILL.md missing section: ${heading}`);
}

// All markdown in the skill: check links and banned external references.
const mdFiles = [];
const walk = (dir) => {
  for (const entry of readdirSync(dir, { withFileTypes: true })) {
    const p = join(dir, entry.name);
    if (entry.isDirectory()) walk(p);
    else if (entry.name.endsWith('.md')) mdFiles.push(p);
  }
};
mdFiles.push(join(root, 'skills', 'README.md'));
walk(skillDir);
const banned = /(stage0|tests\/sequel|src\/sequel|sequel\/projects|book repository)/;
for (const file of mdFiles) {
  const text = read(file);
  check(!banned.test(text), `external implementation reference in ${file}`);
  for (const match of text.matchAll(/\[[^\]]*\]\(([^)]+)\)/g)) {
    let target = match[1].trim().split(/\s+/)[0];
    if (/^(https?:|mailto:|#)/.test(target)) continue;
    target = target.split('#')[0];
    if (!target) continue;
    const resolved = target.startsWith('/')
      ? join(root, target.slice(1))
      : resolve(dirname(file), target);
    check(existsSync(resolved), `dead link in ${file}: ${match[1]}`);
  }
}

const all = mdFiles.map((file) => read(file)).join('\n');
const facts = [
  'exclusive access',
  '[*]T',
  'vec.copy',
  'move',
  'pure fn',
  'par',
  'phx check',
  'phx test',
  'phx fmt',
  'phx.json',
  'check-selfhost.sh',
  '--backend',
  'Result',
  'try',
  'module',
  'seed',
];
for (const fact of facts) check(all.includes(fact), `skill content is missing key fact: ${fact}`);

// --- examples -------------------------------------------------------------
expectOk('check examples', run(['check', 'skills/phyx/examples']));
expectOk('fmt check examples', run(['fmt', '--check', 'skills/phyx/examples']));
for (const backend of ['phyx', 'interp', 'rv32']) {
  expectOk(`test examples (${backend})`, run(['test', 'skills/phyx/examples', '--backend', backend]));
}

const withTemp = (label, fn) => {
  const dir = mkdtempSync(join(tmpdir(), `phyx-skill-${label}-`));
  try {
    return fn(dir);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
};

withTemp('std', (dir) => {
  cpSync(join(skillDir, 'examples-std', 'Main.phx'), join(dir, 'Main.phx'));
  cpSync(join(root, 'lang', 'compiler', 'std'), join(dir, 'std'), { recursive: true });
  expectOk('std example check', run(['check', '.'], dir));
  expectOk('std example test', run(['test', '.'], dir));
});

withTemp('optional', (dir) => {
  cpSync(join(skillDir, 'examples-optional', 'Main.phx'), join(dir, 'Main.phx'));
  cpSync(join(root, 'lang', 'library', 'Int64.phx'), join(dir, 'Int64.phx'));
  cpSync(join(root, 'lang', 'library', 'Float64.phx'), join(dir, 'Float64.phx'));
  expectOk('optional example check', run(['check', '.'], dir));
  expectOk('optional example test', run(['test', '.'], dir));
});

if (errors.length > 0) fail();
console.log(
  `skills ok: ${mdFiles.length} markdown files, ${required.length} assets, examples tested on phyx/interp/rv32 plus std and optional libraries`,
);
