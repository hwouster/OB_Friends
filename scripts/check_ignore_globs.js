// Validate a glob list the way the Obsidian_to_Anki plugin does.
//
// The plugin's own call (from main.js):
//     multimatch(files.map(file => file.path), data.ignored_file_globs)
// file.path is the vault-relative POSIX path.
//
// Usage:  node scripts/check_ignore_globs.js <file.md> [file.md ...]
// Prints one line per file: MATCH / -    for every pattern.
//
// This uses the SAME multimatch package the plugin bundles, so the answer
// is authoritative rather than an approximation.
import { createRequire } from 'module';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const require = createRequire(import.meta.url);
const here = path.dirname(fileURLToPath(import.meta.url));
const VAULT = path.dirname(here);
const DATA = path.join(VAULT, '.obsidian/plugins/obsidian-to-anki-plugin/data.json');

// multimatch is kept OUTSIDE the vault so Obsidian's file index and the
// vault verifiers never see third-party .md files.  Look it up in a few
// plausible locations.
const HOME = process.env.USERPROFILE || process.env.HOME || '';
const MM_CANDIDATES = [
  // Hermes-managed tools dir (primary location)
  path.join(HOME, '.hermes', 'tools', 'node', 'node_modules', 'multimatch'),
  // inside the vault (fallback if someone reinstalls it there)
  path.join(here, 'node_modules', 'multimatch'),
  path.join(VAULT, 'node_modules', 'multimatch'),
];

let multimatch;
let lastErr;
for (const c of MM_CANDIDATES) {
  if (!c || !fs.existsSync(c)) continue;
  try {
    const m = await import('file://' + path.resolve(c).replace(/\\/g, '/') +
                          '/index.js');
    multimatch = m.default || m;
    if (typeof multimatch !== 'function') multimatch = m.multimatch;
    if (typeof multimatch === 'function') break;
  } catch (e) { lastErr = e; }
}
if (typeof multimatch !== 'function') {
  console.error('multimatch not available.');
  console.error('Install it:  npm install multimatch --prefix "' +
                path.join(HOME, '.hermes', 'tools', 'node') + '"');
  if (lastErr) console.error(lastErr.message);
  process.exit(2);
}
if (typeof multimatch !== 'function') {
  console.error('multimatch did not resolve to a function');
  process.exit(2);
}

const data = JSON.parse(fs.readFileSync(DATA, 'utf-8'));
const globs = data.settings?.IGNORED_FILE_GLOBS ?? [];

const targets = process.argv.slice(2);
if (!targets.length) {
  console.error('usage: node check_ignore_globs.js <file.md> [...]');
  process.exit(2);
}

const hits = multimatch(targets, globs);

console.log('IGNORED_FILE_GLOBS =', JSON.stringify(globs));
console.log('');
for (const t of targets) {
  const matched = hits.includes(t);
  console.log(`${matched ? 'MATCH  ' : '-      '} ${t}`);
}

// Which single pattern matched, for debugging
console.log('');
for (const t of targets) {
  for (const g of globs) {
    if (multimatch([t], [g]).includes(t)) {
      console.log(`  "${t}"  <- matched by  "${g}"`);
      break;
    }
  }
}
