// Build the folder GitHub Pages serves: game files only, a versioned service worker and its precache list.
// Run: node tools/build_site.mjs [outDir]   (default _site)
import { cpSync, mkdirSync, readdirSync, readFileSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const out = join(root, process.argv[2] || '_site');
const version = (process.env.GITHUB_SHA || `local-${Date.now()}`).slice(0, 12);

rmSync(out, { recursive: true, force: true });
mkdirSync(out, { recursive: true });
for (const f of ['index.html', 'manifest.webmanifest']) cpSync(join(root, f), join(out, f));
cpSync(join(root, 'assets'), join(out, 'assets'), { recursive: true });
writeFileSync(join(out, '.nojekyll'), '');
writeFileSync(join(out, 'sw.js'), readFileSync(join(root, 'sw.js'), 'utf8').replace('__VERSION__', version));

const files = [];
const walk = dir => {
  for (const name of readdirSync(join(out, dir))) {
    const rel = dir ? `${dir}/${name}` : name;
    if (statSync(join(out, rel)).isDirectory()) walk(rel);
    else if (!['sw.js', '.nojekyll'].includes(rel)) files.push(rel);
  }
};
walk('');
writeFileSync(join(out, 'precache.json'), JSON.stringify({ version, files: ['./', ...files] }));
console.log(`site built: version ${version}, ${files.length} files`);
