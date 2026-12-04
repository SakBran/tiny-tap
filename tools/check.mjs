// CI check for Tiny Tap: the page script parses and every picture and voice clip it needs exists.
// Run: node tools/check.mjs
import { existsSync, readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import vm from 'node:vm';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const html = readFileSync(join(root, 'index.html'), 'utf8');
const problems = [];

// 1. inline script must parse
const script = html.match(/<script>([\s\S]*?)<\/script>/);
if (!script) problems.push('no inline <script> found in index.html');
else {
  try { new vm.Script(script[1], { filename: 'index.html <script>' }); }
  catch (e) { problems.push(`script syntax error: ${e.message}`); }
}

// 2. pictures (same lists as the game; keep in sync with ANIMALS / FRUITS in index.html)
const ANIMALS = ['cow', 'dog', 'cat', 'duck', 'sheep', 'pig', 'lion', 'frog'];
const FRUITS = ['apple', 'banana', 'orange', 'strawberry'];
const FLAVOURS = ['strawberry', 'chocolate', 'vanilla', 'mint', 'blueberry'];
const PTOPS = ['tomato', 'mushroom', 'pepperoni', 'pepper', 'olive', 'pineapple', 'corn', 'basil', 'prawn', 'ham'];   // pictures only, the pizza game is silent
const images = new Set(['tree', 'flowers', 'jar_chili', 'jar_herb', 'jar_honey', ...ANIMALS, ...FRUITS, ...FLAVOURS.map(f => `scoop_${f}`), ...PTOPS.map(p => `top_${p}`)]);
for (const m of html.matchAll(/pic\('([a-z0-9_]+)'\)/g)) images.add(m[1]);
for (const m of html.matchAll(/assets\/img\/([a-z0-9_]+)\.webp/g)) images.add(m[1]);
for (const name of images) {
  if (!existsSync(join(root, 'assets', 'img', `${name}.webp`))) problems.push(`missing picture: assets/img/${name}.webp`);
}
for (const a of ANIMALS) if (!html.includes(`name: '${a[0].toUpperCase()}${a.slice(1)}'`)) problems.push(`animal list out of sync: ${a}`);
for (const f of FRUITS) if (!html.includes(`one: '${f}'`)) problems.push(`fruit list out of sync: ${f}`);

// 3. voice clips (same id rules as tools/gen_voice.py)
const COLOURS = ['red', 'blue', 'yellow', 'green', 'orange', 'purple', 'pink'];
const SHAPES = ['circle', 'square', 'triangle', 'star', 'heart'];
const clips = ['hello', 'pop', 'tap_animal', 'try', 'cheer1', 'cheer2', 'cheer3', 'cheer4', 'cheer5'];
for (const c of COLOURS) {
  clips.push(`c_${c}`);
  for (const s of SHAPES) clips.push(`find_${c}_${s}`, `yes_${c}_${s}`);
}
for (const a of ANIMALS) clips.push(`a_${a}`);
clips.push('ice_pick', 'ice_scoop', 'ice_top', 'ice_eat', 'yum', 'scoop1', 'scoop2', 'scoop3', 't_cherry', 't_sprinkles', 't_cookie',
  'n6');
clips.push('hs_walls', 'hs_roof', 'hs_door', 'hs_win', 'hs_chim', 'hs_garden', 'hs_done', 'w_square', 'w_circle', 'w_star',
  'gd_tree', 'gd_flowers', 'gd_dog', 'gd_cat');
for (const f of FLAVOURS) clips.push(`fl_${f}`);
for (let i = 1; i <= 5; i++) clips.push(`n${i}`);
for (const f of FRUITS) {
  clips.push(`count_${f}`);
  for (let i = 1; i <= 5; i++) clips.push(`total_${i}_${f}`);
}
for (const id of clips) {
  if (!existsSync(join(root, 'assets', 'audio', `${id}.mp3`))) problems.push(`missing voice clip: assets/audio/${id}.mp3`);
}

// 4. PWA files
for (const f of ['manifest.webmanifest', 'sw.js', 'assets/icons/icon-192.png', 'assets/icons/icon-512.png', 'assets/icons/maskable-512.png']) {
  if (!existsSync(join(root, f))) problems.push(`missing PWA file: ${f}`);
}
try { JSON.parse(readFileSync(join(root, 'manifest.webmanifest'), 'utf8')); } catch (e) { problems.push(`manifest is not valid JSON: ${e.message}`); }

if (problems.length) {
  console.error(`FAILED: ${problems.length} problem(s)\n- ${problems.join('\n- ')}`);
  process.exit(1);
}
console.log(`OK: script parses, ${images.size} pictures and ${clips.length} voice clips present`);
